from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime, timedelta
from bson import ObjectId
from decimal import Decimal

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Helper function to convert ObjectId to string
def convert_objectid(doc):
    if doc and '_id' in doc:
        doc['_id'] = str(doc['_id'])
    return doc

# ==================== DATA MODELS ====================

class IndividualCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    notes: Optional[str] = None

class IndividualResponse(BaseModel):
    id: str
    name: str
    phone: Optional[str] = None
    notes: Optional[str] = None
    total_credit: float  # Money lent to this person
    total_debit: float   # Money borrowed from this person
    net_balance: float   # Positive = they owe us, Negative = we owe them
    created_at: datetime
    updated_at: datetime

class LoanCreate(BaseModel):
    individual_id: str
    loan_type: Literal["LENT", "BORROWED"]
    principal: float
    interest_type: Literal["NONE", "FIXED", "RATE"] = "NONE"
    interest_amount: Optional[float] = 0.0
    interest_rate: Optional[float] = 0.0  # Percentage per annum
    start_date: datetime
    repayment_period_days: Optional[int] = None
    installments: Optional[int] = None
    installment_frequency: Optional[Literal["DAILY", "WEEKLY", "MONTHLY"]] = None
    notes: Optional[str] = None

class LoanResponse(BaseModel):
    id: str
    individual_id: str
    individual_name: str
    loan_type: Literal["LENT", "BORROWED"]
    principal: float
    interest_type: str
    interest_amount: float
    interest_rate: float
    total_amount: float
    outstanding_balance: float
    start_date: datetime
    end_date: Optional[datetime] = None
    repayment_period_days: Optional[int] = None
    installments: Optional[int] = None
    installment_frequency: Optional[str] = None
    status: Literal["ACTIVE", "PARTIALLY_PAID", "PAID"]
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class RepaymentCreate(BaseModel):
    loan_id: str
    amount: float
    payment_date: datetime
    notes: Optional[str] = None

class RepaymentResponse(BaseModel):
    id: str
    loan_id: str
    amount: float
    payment_date: datetime
    notes: Optional[str] = None
    created_at: datetime

class DashboardStats(BaseModel):
    total_receivable: float  # Total money to be received (lent out)
    total_payable: float     # Total money to be paid (borrowed)
    net_position: float      # Net financial position
    active_loans_count: int
    total_individuals: int

# ==================== HELPER FUNCTIONS ====================

def calculate_total_amount(loan):
    """Calculate total amount including principal and interest"""
    principal = float(loan['principal'])
    
    if loan['interest_type'] == 'FIXED':
        return principal + float(loan.get('interest_amount', 0))
    elif loan['interest_type'] == 'RATE':
        rate = float(loan.get('interest_rate', 0))
        days = loan.get('repayment_period_days', 0) or 0
        # Simple interest: P * R * T / 100 (T in years)
        interest = principal * rate * (days / 365) / 100
        return principal + interest
    else:
        return principal

async def recalculate_individual_balance(individual_id: str):
    """Recalculate and update individual's credit, debit, and net balance"""
    # Get all loans for this individual
    lent_loans = await db.loans.find({
        'individual_id': individual_id,
        'loan_type': 'LENT'
    }).to_list(1000)
    
    borrowed_loans = await db.loans.find({
        'individual_id': individual_id,
        'loan_type': 'BORROWED'
    }).to_list(1000)
    
    # Calculate total credit (money lent - what they owe us)
    total_credit = sum(float(loan['outstanding_balance']) for loan in lent_loans)
    
    # Calculate total debit (money borrowed - what we owe them)
    total_debit = sum(float(loan['outstanding_balance']) for loan in borrowed_loans)
    
    # Net balance: positive means they owe us, negative means we owe them
    net_balance = total_credit - total_debit
    
    # Update individual record
    await db.individuals.update_one(
        {'_id': ObjectId(individual_id)},
        {
            '$set': {
                'total_credit': total_credit,
                'total_debit': total_debit,
                'net_balance': net_balance,
                'updated_at': datetime.utcnow()
            }
        }
    )
    
    return total_credit, total_debit, net_balance

# ==================== INDIVIDUAL ROUTES ====================

@api_router.post("/individuals", response_model=IndividualResponse)
async def create_individual(data: IndividualCreate):
    """Create a new individual profile"""
    individual = {
        'name': data.name,
        'phone': data.phone,
        'notes': data.notes,
        'total_credit': 0.0,
        'total_debit': 0.0,
        'net_balance': 0.0,
        'created_at': datetime.utcnow(),
        'updated_at': datetime.utcnow()
    }
    
    result = await db.individuals.insert_one(individual)
    individual['_id'] = result.inserted_id
    
    return IndividualResponse(
        id=str(individual['_id']),
        name=individual['name'],
        phone=individual['phone'],
        notes=individual['notes'],
        total_credit=individual['total_credit'],
        total_debit=individual['total_debit'],
        net_balance=individual['net_balance'],
        created_at=individual['created_at'],
        updated_at=individual['updated_at']
    )

@api_router.get("/individuals", response_model=List[IndividualResponse])
async def get_all_individuals():
    """Get all individuals"""
    individuals = await db.individuals.find().sort('name', 1).to_list(1000)
    
    return [
        IndividualResponse(
            id=str(ind['_id']),
            name=ind['name'],
            phone=ind.get('phone'),
            notes=ind.get('notes'),
            total_credit=ind['total_credit'],
            total_debit=ind['total_debit'],
            net_balance=ind['net_balance'],
            created_at=ind['created_at'],
            updated_at=ind['updated_at']
        )
        for ind in individuals
    ]

@api_router.get("/individuals/{individual_id}", response_model=IndividualResponse)
async def get_individual(individual_id: str):
    """Get a specific individual by ID"""
    individual = await db.individuals.find_one({'_id': ObjectId(individual_id)})
    
    if not individual:
        raise HTTPException(status_code=404, detail="Individual not found")
    
    return IndividualResponse(
        id=str(individual['_id']),
        name=individual['name'],
        phone=individual.get('phone'),
        notes=individual.get('notes'),
        total_credit=individual['total_credit'],
        total_debit=individual['total_debit'],
        net_balance=individual['net_balance'],
        created_at=individual['created_at'],
        updated_at=individual['updated_at']
    )

# ==================== LOAN ROUTES ====================

@api_router.post("/loans", response_model=LoanResponse)
async def create_loan(data: LoanCreate):
    """Create a new loan (lent or borrowed)"""
    # Verify individual exists
    individual = await db.individuals.find_one({'_id': ObjectId(data.individual_id)})
    if not individual:
        raise HTTPException(status_code=404, detail="Individual not found")
    
    # Calculate total amount
    loan_dict = data.dict()
    total_amount = calculate_total_amount(loan_dict)
    
    # Calculate end date if repayment period is specified
    end_date = None
    if data.repayment_period_days:
        end_date = data.start_date + timedelta(days=data.repayment_period_days)
    
    loan = {
        'individual_id': data.individual_id,
        'loan_type': data.loan_type,
        'principal': float(data.principal),
        'interest_type': data.interest_type,
        'interest_amount': float(data.interest_amount or 0),
        'interest_rate': float(data.interest_rate or 0),
        'total_amount': total_amount,
        'outstanding_balance': total_amount,
        'start_date': data.start_date,
        'end_date': end_date,
        'repayment_period_days': data.repayment_period_days,
        'installments': data.installments,
        'installment_frequency': data.installment_frequency,
        'status': 'ACTIVE',
        'notes': data.notes,
        'created_at': datetime.utcnow(),
        'updated_at': datetime.utcnow()
    }
    
    result = await db.loans.insert_one(loan)
    loan['_id'] = result.inserted_id
    
    # Recalculate individual balance
    await recalculate_individual_balance(data.individual_id)
    
    return LoanResponse(
        id=str(loan['_id']),
        individual_id=loan['individual_id'],
        individual_name=individual['name'],
        loan_type=loan['loan_type'],
        principal=loan['principal'],
        interest_type=loan['interest_type'],
        interest_amount=loan['interest_amount'],
        interest_rate=loan['interest_rate'],
        total_amount=loan['total_amount'],
        outstanding_balance=loan['outstanding_balance'],
        start_date=loan['start_date'],
        end_date=loan.get('end_date'),
        repayment_period_days=loan.get('repayment_period_days'),
        installments=loan.get('installments'),
        installment_frequency=loan.get('installment_frequency'),
        status=loan['status'],
        notes=loan.get('notes'),
        created_at=loan['created_at'],
        updated_at=loan['updated_at']
    )

@api_router.get("/loans", response_model=List[LoanResponse])
async def get_all_loans(loan_type: Optional[str] = None, status: Optional[str] = None):
    """Get all loans with optional filters"""
    query = {}
    if loan_type:
        query['loan_type'] = loan_type
    if status:
        query['status'] = status
    
    loans = await db.loans.find(query).sort('start_date', -1).to_list(1000)
    
    result = []
    for loan in loans:
        individual = await db.individuals.find_one({'_id': ObjectId(loan['individual_id'])})
        result.append(LoanResponse(
            id=str(loan['_id']),
            individual_id=loan['individual_id'],
            individual_name=individual['name'] if individual else 'Unknown',
            loan_type=loan['loan_type'],
            principal=loan['principal'],
            interest_type=loan['interest_type'],
            interest_amount=loan['interest_amount'],
            interest_rate=loan['interest_rate'],
            total_amount=loan['total_amount'],
            outstanding_balance=loan['outstanding_balance'],
            start_date=loan['start_date'],
            end_date=loan.get('end_date'),
            repayment_period_days=loan.get('repayment_period_days'),
            installments=loan.get('installments'),
            installment_frequency=loan.get('installment_frequency'),
            status=loan['status'],
            notes=loan.get('notes'),
            created_at=loan['created_at'],
            updated_at=loan['updated_at']
        ))
    
    return result

@api_router.get("/individuals/{individual_id}/loans", response_model=List[LoanResponse])
async def get_individual_loans(individual_id: str):
    """Get all loans for a specific individual"""
    # Verify individual exists
    individual = await db.individuals.find_one({'_id': ObjectId(individual_id)})
    if not individual:
        raise HTTPException(status_code=404, detail="Individual not found")
    
    loans = await db.loans.find({'individual_id': individual_id}).sort('start_date', -1).to_list(1000)
    
    return [
        LoanResponse(
            id=str(loan['_id']),
            individual_id=loan['individual_id'],
            individual_name=individual['name'],
            loan_type=loan['loan_type'],
            principal=loan['principal'],
            interest_type=loan['interest_type'],
            interest_amount=loan['interest_amount'],
            interest_rate=loan['interest_rate'],
            total_amount=loan['total_amount'],
            outstanding_balance=loan['outstanding_balance'],
            start_date=loan['start_date'],
            end_date=loan.get('end_date'),
            repayment_period_days=loan.get('repayment_period_days'),
            installments=loan.get('installments'),
            installment_frequency=loan.get('installment_frequency'),
            status=loan['status'],
            notes=loan.get('notes'),
            created_at=loan['created_at'],
            updated_at=loan['updated_at']
        )
        for loan in loans
    ]

@api_router.get("/loans/{loan_id}", response_model=LoanResponse)
async def get_loan(loan_id: str):
    """Get a specific loan by ID"""
    loan = await db.loans.find_one({'_id': ObjectId(loan_id)})
    
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    individual = await db.individuals.find_one({'_id': ObjectId(loan['individual_id'])})
    
    return LoanResponse(
        id=str(loan['_id']),
        individual_id=loan['individual_id'],
        individual_name=individual['name'] if individual else 'Unknown',
        loan_type=loan['loan_type'],
        principal=loan['principal'],
        interest_type=loan['interest_type'],
        interest_amount=loan['interest_amount'],
        interest_rate=loan['interest_rate'],
        total_amount=loan['total_amount'],
        outstanding_balance=loan['outstanding_balance'],
        start_date=loan['start_date'],
        end_date=loan.get('end_date'),
        repayment_period_days=loan.get('repayment_period_days'),
        installments=loan.get('installments'),
        installment_frequency=loan.get('installment_frequency'),
        status=loan['status'],
        notes=loan.get('notes'),
        created_at=loan['created_at'],
        updated_at=loan['updated_at']
    )

# ==================== REPAYMENT ROUTES ====================

@api_router.post("/repayments", response_model=RepaymentResponse)
async def create_repayment(data: RepaymentCreate):
    """Record a repayment for a loan"""
    # Verify loan exists
    loan = await db.loans.find_one({'_id': ObjectId(data.loan_id)})
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    if loan['status'] == 'PAID':
        raise HTTPException(status_code=400, detail="Loan is already fully paid")
    
    # Create repayment record
    repayment = {
        'loan_id': data.loan_id,
        'amount': float(data.amount),
        'payment_date': data.payment_date,
        'notes': data.notes,
        'created_at': datetime.utcnow()
    }
    
    result = await db.repayments.insert_one(repayment)
    repayment['_id'] = result.inserted_id
    
    # Update loan outstanding balance
    new_balance = float(loan['outstanding_balance']) - float(data.amount)
    
    # Determine new status
    new_status = loan['status']
    if new_balance <= 0:
        new_status = 'PAID'
        new_balance = 0
    elif new_balance < float(loan['total_amount']):
        new_status = 'PARTIALLY_PAID'
    
    await db.loans.update_one(
        {'_id': ObjectId(data.loan_id)},
        {
            '$set': {
                'outstanding_balance': new_balance,
                'status': new_status,
                'updated_at': datetime.utcnow()
            }
        }
    )
    
    # Recalculate individual balance
    await recalculate_individual_balance(loan['individual_id'])
    
    return RepaymentResponse(
        id=str(repayment['_id']),
        loan_id=repayment['loan_id'],
        amount=repayment['amount'],
        payment_date=repayment['payment_date'],
        notes=repayment.get('notes'),
        created_at=repayment['created_at']
    )

@api_router.get("/loans/{loan_id}/repayments", response_model=List[RepaymentResponse])
async def get_loan_repayments(loan_id: str):
    """Get all repayments for a specific loan"""
    repayments = await db.repayments.find({'loan_id': loan_id}).sort('payment_date', -1).to_list(1000)
    
    return [
        RepaymentResponse(
            id=str(rep['_id']),
            loan_id=rep['loan_id'],
            amount=rep['amount'],
            payment_date=rep['payment_date'],
            notes=rep.get('notes'),
            created_at=rep['created_at']
        )
        for rep in repayments
    ]

# ==================== DASHBOARD ROUTES ====================

@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    """Get dashboard statistics"""
    # Get all active and partially paid loans
    lent_loans = await db.loans.find({
        'loan_type': 'LENT',
        'status': {'$in': ['ACTIVE', 'PARTIALLY_PAID']}
    }).to_list(1000)
    
    borrowed_loans = await db.loans.find({
        'loan_type': 'BORROWED',
        'status': {'$in': ['ACTIVE', 'PARTIALLY_PAID']}
    }).to_list(1000)
    
    total_receivable = sum(float(loan['outstanding_balance']) for loan in lent_loans)
    total_payable = sum(float(loan['outstanding_balance']) for loan in borrowed_loans)
    
    net_position = total_receivable - total_payable
    
    active_loans_count = len(lent_loans) + len(borrowed_loans)
    
    total_individuals = await db.individuals.count_documents({})
    
    return DashboardStats(
        total_receivable=total_receivable,
        total_payable=total_payable,
        net_position=net_position,
        active_loans_count=active_loans_count,
        total_individuals=total_individuals
    )

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
