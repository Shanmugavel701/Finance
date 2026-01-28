#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for LenderTrack
Tests all individual, loan, repayment, and dashboard APIs
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, Any
import sys

# Backend URL from environment
BACKEND_URL = "https://lendertrack.preview.emergentagent.com/api"

class LenderTrackTester:
    def __init__(self):
        self.session = requests.Session()
        self.test_data = {}
        self.failed_tests = []
        self.passed_tests = []
        
    def log_result(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        if success:
            self.passed_tests.append(test_name)
            print(f"✅ {test_name}: PASSED {details}")
        else:
            self.failed_tests.append(test_name)
            print(f"❌ {test_name}: FAILED {details}")
    
    def make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> Dict[str, Any]:
        """Make HTTP request and return response"""
        url = f"{BACKEND_URL}{endpoint}"
        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data)
            elif method.upper() == "PUT":
                response = self.session.put(url, json=data)
            elif method.upper() == "DELETE":
                response = self.session.delete(url)
            
            return {
                "status_code": response.status_code,
                "data": response.json() if response.content else {},
                "success": 200 <= response.status_code < 300
            }
        except Exception as e:
            return {
                "status_code": 0,
                "data": {"error": str(e)},
                "success": False
            }

    def test_create_individual(self):
        """Test POST /api/individuals"""
        print("\n=== Testing Individual Creation ===")
        
        # Test 1: Create Rajesh
        individual_data = {
            "name": "Rajesh Kumar",
            "phone": "+91-9876543210",
            "notes": "Regular customer from Mumbai"
        }
        
        response = self.make_request("POST", "/individuals", individual_data)
        
        if response["success"] and response["data"].get("id"):
            self.test_data["rajesh_id"] = response["data"]["id"]
            expected_fields = ["id", "name", "phone", "notes", "total_credit", "total_debit", "net_balance"]
            
            if all(field in response["data"] for field in expected_fields):
                if (response["data"]["total_credit"] == 0.0 and 
                    response["data"]["total_debit"] == 0.0 and 
                    response["data"]["net_balance"] == 0.0):
                    self.log_result("Create Individual - Rajesh", True, f"ID: {self.test_data['rajesh_id']}")
                else:
                    self.log_result("Create Individual - Rajesh", False, "Initial balances not zero")
            else:
                self.log_result("Create Individual - Rajesh", False, "Missing required fields")
        else:
            self.log_result("Create Individual - Rajesh", False, f"Status: {response['status_code']}, Error: {response['data']}")
        
        # Test 2: Create Priya
        individual_data = {
            "name": "Priya Sharma",
            "phone": "+91-9123456789",
            "notes": "Business partner from Delhi"
        }
        
        response = self.make_request("POST", "/individuals", individual_data)
        
        if response["success"] and response["data"].get("id"):
            self.test_data["priya_id"] = response["data"]["id"]
            self.log_result("Create Individual - Priya", True, f"ID: {self.test_data['priya_id']}")
        else:
            self.log_result("Create Individual - Priya", False, f"Status: {response['status_code']}")

    def test_get_individuals(self):
        """Test GET /api/individuals"""
        print("\n=== Testing Get All Individuals ===")
        
        response = self.make_request("GET", "/individuals")
        
        if response["success"]:
            individuals = response["data"]
            if isinstance(individuals, list) and len(individuals) >= 2:
                # Check if our created individuals are in the list
                names = [ind["name"] for ind in individuals]
                if "Rajesh Kumar" in names and "Priya Sharma" in names:
                    self.log_result("Get All Individuals", True, f"Found {len(individuals)} individuals")
                else:
                    self.log_result("Get All Individuals", False, "Created individuals not found in list")
            else:
                self.log_result("Get All Individuals", False, f"Expected list with 2+ items, got: {type(individuals)}")
        else:
            self.log_result("Get All Individuals", False, f"Status: {response['status_code']}")

    def test_get_individual_by_id(self):
        """Test GET /api/individuals/{id}"""
        print("\n=== Testing Get Individual by ID ===")
        
        if "rajesh_id" not in self.test_data:
            self.log_result("Get Individual by ID", False, "No individual ID available")
            return
        
        response = self.make_request("GET", f"/individuals/{self.test_data['rajesh_id']}")
        
        if response["success"]:
            individual = response["data"]
            if individual.get("name") == "Rajesh Kumar":
                self.log_result("Get Individual by ID", True, f"Retrieved: {individual['name']}")
            else:
                self.log_result("Get Individual by ID", False, f"Wrong individual returned: {individual.get('name')}")
        else:
            self.log_result("Get Individual by ID", False, f"Status: {response['status_code']}")

    def test_create_loans(self):
        """Test POST /api/loans with different scenarios"""
        print("\n=== Testing Loan Creation ===")
        
        if "rajesh_id" not in self.test_data:
            self.log_result("Create Loans", False, "No individual ID available")
            return
        
        # Test 1: Simple LENT loan with no interest
        loan_data = {
            "individual_id": self.test_data["rajesh_id"],
            "loan_type": "LENT",
            "principal": 10000.0,
            "interest_type": "NONE",
            "start_date": datetime.now().isoformat(),
            "notes": "Emergency loan for medical expenses"
        }
        
        response = self.make_request("POST", "/loans", loan_data)
        
        if response["success"] and response["data"].get("id"):
            self.test_data["simple_loan_id"] = response["data"]["id"]
            loan = response["data"]
            
            if (loan["total_amount"] == 10000.0 and 
                loan["outstanding_balance"] == 10000.0 and 
                loan["status"] == "ACTIVE"):
                self.log_result("Create Simple LENT Loan", True, f"₹{loan['total_amount']} loan created")
            else:
                self.log_result("Create Simple LENT Loan", False, f"Incorrect amounts or status")
        else:
            self.log_result("Create Simple LENT Loan", False, f"Status: {response['status_code']}")
        
        # Test 2: LENT loan with FIXED interest
        loan_data = {
            "individual_id": self.test_data["rajesh_id"],
            "loan_type": "LENT",
            "principal": 10000.0,
            "interest_type": "FIXED",
            "interest_amount": 1500.0,
            "start_date": datetime.now().isoformat(),
            "repayment_period_days": 90,
            "notes": "Business loan with fixed interest"
        }
        
        response = self.make_request("POST", "/loans", loan_data)
        
        if response["success"] and response["data"].get("id"):
            self.test_data["fixed_interest_loan_id"] = response["data"]["id"]
            loan = response["data"]
            
            if loan["total_amount"] == 11500.0:  # 10000 + 1500
                self.log_result("Create FIXED Interest Loan", True, f"₹{loan['total_amount']} total (₹1500 interest)")
            else:
                self.log_result("Create FIXED Interest Loan", False, f"Expected ₹11500, got ₹{loan['total_amount']}")
        else:
            self.log_result("Create FIXED Interest Loan", False, f"Status: {response['status_code']}")
        
        # Test 3: LENT loan with RATE interest (12% p.a. for 365 days)
        loan_data = {
            "individual_id": self.test_data["rajesh_id"],
            "loan_type": "LENT",
            "principal": 10000.0,
            "interest_type": "RATE",
            "interest_rate": 12.0,
            "start_date": datetime.now().isoformat(),
            "repayment_period_days": 365,
            "notes": "Annual loan with 12% interest rate"
        }
        
        response = self.make_request("POST", "/loans", loan_data)
        
        if response["success"] and response["data"].get("id"):
            self.test_data["rate_interest_loan_id"] = response["data"]["id"]
            loan = response["data"]
            
            # Expected: 10000 + (10000 * 12 * 365/365 / 100) = 10000 + 1200 = 11200
            expected_total = 11200.0
            if abs(loan["total_amount"] - expected_total) < 0.01:
                self.log_result("Create RATE Interest Loan", True, f"₹{loan['total_amount']} total (12% p.a.)")
            else:
                self.log_result("Create RATE Interest Loan", False, f"Expected ₹{expected_total}, got ₹{loan['total_amount']}")
        else:
            self.log_result("Create RATE Interest Loan", False, f"Status: {response['status_code']}")

    def test_create_multiple_loans_priya(self):
        """Test multiple loans for Priya"""
        print("\n=== Testing Multiple Loans for Priya ===")
        
        if "priya_id" not in self.test_data:
            self.log_result("Multiple Loans - Priya", False, "No Priya ID available")
            return
        
        # Create 2 LENT loans to Priya
        loan1_data = {
            "individual_id": self.test_data["priya_id"],
            "loan_type": "LENT",
            "principal": 5000.0,
            "interest_type": "NONE",
            "start_date": datetime.now().isoformat(),
            "notes": "First loan to Priya"
        }
        
        response1 = self.make_request("POST", "/loans", loan1_data)
        
        loan2_data = {
            "individual_id": self.test_data["priya_id"],
            "loan_type": "LENT",
            "principal": 3000.0,
            "interest_type": "NONE",
            "start_date": datetime.now().isoformat(),
            "notes": "Second loan to Priya"
        }
        
        response2 = self.make_request("POST", "/loans", loan2_data)
        
        # Create 1 BORROWED loan from Priya
        loan3_data = {
            "individual_id": self.test_data["priya_id"],
            "loan_type": "BORROWED",
            "principal": 2000.0,
            "interest_type": "NONE",
            "start_date": datetime.now().isoformat(),
            "notes": "Borrowed from Priya"
        }
        
        response3 = self.make_request("POST", "/loans", loan3_data)
        
        if all(r["success"] for r in [response1, response2, response3]):
            self.test_data["priya_loan1_id"] = response1["data"]["id"]
            self.test_data["priya_loan2_id"] = response2["data"]["id"]
            self.test_data["priya_borrowed_id"] = response3["data"]["id"]
            self.log_result("Create Multiple Loans - Priya", True, "2 LENT + 1 BORROWED loans created")
        else:
            self.log_result("Create Multiple Loans - Priya", False, "Failed to create all loans")

    def test_get_loans(self):
        """Test GET /api/loans with filters"""
        print("\n=== Testing Get All Loans ===")
        
        # Test 1: Get all loans
        response = self.make_request("GET", "/loans")
        
        if response["success"]:
            loans = response["data"]
            if isinstance(loans, list) and len(loans) >= 5:  # We created at least 5 loans
                self.log_result("Get All Loans", True, f"Retrieved {len(loans)} loans")
            else:
                self.log_result("Get All Loans", False, f"Expected 5+ loans, got {len(loans) if isinstance(loans, list) else 'non-list'}")
        else:
            self.log_result("Get All Loans", False, f"Status: {response['status_code']}")
        
        # Test 2: Get LENT loans only
        response = self.make_request("GET", "/loans", params={"loan_type": "LENT"})
        
        if response["success"]:
            lent_loans = response["data"]
            if isinstance(lent_loans, list):
                all_lent = all(loan["loan_type"] == "LENT" for loan in lent_loans)
                if all_lent:
                    self.log_result("Get LENT Loans Filter", True, f"Retrieved {len(lent_loans)} LENT loans")
                else:
                    self.log_result("Get LENT Loans Filter", False, "Non-LENT loans in filtered results")
            else:
                self.log_result("Get LENT Loans Filter", False, "Response not a list")
        else:
            self.log_result("Get LENT Loans Filter", False, f"Status: {response['status_code']}")
        
        # Test 3: Get ACTIVE loans only
        response = self.make_request("GET", "/loans", params={"status": "ACTIVE"})
        
        if response["success"]:
            active_loans = response["data"]
            if isinstance(active_loans, list):
                all_active = all(loan["status"] == "ACTIVE" for loan in active_loans)
                if all_active:
                    self.log_result("Get ACTIVE Loans Filter", True, f"Retrieved {len(active_loans)} ACTIVE loans")
                else:
                    self.log_result("Get ACTIVE Loans Filter", False, "Non-ACTIVE loans in filtered results")
            else:
                self.log_result("Get ACTIVE Loans Filter", False, "Response not a list")
        else:
            self.log_result("Get ACTIVE Loans Filter", False, f"Status: {response['status_code']}")

    def test_get_individual_loans(self):
        """Test GET /api/individuals/{id}/loans"""
        print("\n=== Testing Get Individual Loans ===")
        
        if "rajesh_id" not in self.test_data:
            self.log_result("Get Individual Loans", False, "No individual ID available")
            return
        
        response = self.make_request("GET", f"/individuals/{self.test_data['rajesh_id']}/loans")
        
        if response["success"]:
            loans = response["data"]
            if isinstance(loans, list) and len(loans) >= 3:  # Rajesh should have 3 loans
                all_rajesh = all(loan["individual_id"] == self.test_data["rajesh_id"] for loan in loans)
                if all_rajesh:
                    self.log_result("Get Individual Loans", True, f"Retrieved {len(loans)} loans for Rajesh")
                else:
                    self.log_result("Get Individual Loans", False, "Loans for wrong individual returned")
            else:
                self.log_result("Get Individual Loans", False, f"Expected 3+ loans for Rajesh, got {len(loans) if isinstance(loans, list) else 'non-list'}")
        else:
            self.log_result("Get Individual Loans", False, f"Status: {response['status_code']}")

    def test_get_loan_by_id(self):
        """Test GET /api/loans/{id}"""
        print("\n=== Testing Get Loan by ID ===")
        
        if "simple_loan_id" not in self.test_data:
            self.log_result("Get Loan by ID", False, "No loan ID available")
            return
        
        response = self.make_request("GET", f"/loans/{self.test_data['simple_loan_id']}")
        
        if response["success"]:
            loan = response["data"]
            if (loan.get("id") == self.test_data["simple_loan_id"] and 
                loan.get("individual_name") == "Rajesh Kumar"):
                self.log_result("Get Loan by ID", True, f"Retrieved loan for {loan['individual_name']}")
            else:
                self.log_result("Get Loan by ID", False, "Wrong loan or individual returned")
        else:
            self.log_result("Get Loan by ID", False, f"Status: {response['status_code']}")

    def test_repayments(self):
        """Test repayment functionality"""
        print("\n=== Testing Repayments ===")
        
        if "simple_loan_id" not in self.test_data:
            self.log_result("Repayments", False, "No loan ID available")
            return
        
        # Test 1: Partial repayment (₹4000 out of ₹10000)
        repayment_data = {
            "loan_id": self.test_data["simple_loan_id"],
            "amount": 4000.0,
            "payment_date": datetime.now().isoformat(),
            "notes": "Partial payment - first installment"
        }
        
        response = self.make_request("POST", "/repayments", repayment_data)
        
        if response["success"] and response["data"].get("id"):
            self.test_data["repayment1_id"] = response["data"]["id"]
            
            # Check if loan status updated
            loan_response = self.make_request("GET", f"/loans/{self.test_data['simple_loan_id']}")
            
            if loan_response["success"]:
                loan = loan_response["data"]
                if (loan["status"] == "PARTIALLY_PAID" and 
                    loan["outstanding_balance"] == 6000.0):
                    self.log_result("Partial Repayment", True, f"Status: {loan['status']}, Balance: ₹{loan['outstanding_balance']}")
                else:
                    self.log_result("Partial Repayment", False, f"Status: {loan['status']}, Balance: ₹{loan['outstanding_balance']}")
            else:
                self.log_result("Partial Repayment", False, "Could not verify loan update")
        else:
            self.log_result("Partial Repayment", False, f"Status: {response['status_code']}")
        
        # Test 2: Full repayment (remaining ₹6000)
        repayment_data = {
            "loan_id": self.test_data["simple_loan_id"],
            "amount": 6000.0,
            "payment_date": datetime.now().isoformat(),
            "notes": "Final payment - loan closure"
        }
        
        response = self.make_request("POST", "/repayments", repayment_data)
        
        if response["success"] and response["data"].get("id"):
            self.test_data["repayment2_id"] = response["data"]["id"]
            
            # Check if loan status updated to PAID
            loan_response = self.make_request("GET", f"/loans/{self.test_data['simple_loan_id']}")
            
            if loan_response["success"]:
                loan = loan_response["data"]
                if (loan["status"] == "PAID" and 
                    loan["outstanding_balance"] == 0.0):
                    self.log_result("Full Repayment", True, f"Status: {loan['status']}, Balance: ₹{loan['outstanding_balance']}")
                else:
                    self.log_result("Full Repayment", False, f"Status: {loan['status']}, Balance: ₹{loan['outstanding_balance']}")
            else:
                self.log_result("Full Repayment", False, "Could not verify loan update")
        else:
            self.log_result("Full Repayment", False, f"Status: {response['status_code']}")

    def test_get_loan_repayments(self):
        """Test GET /api/loans/{id}/repayments"""
        print("\n=== Testing Get Loan Repayments ===")
        
        if "simple_loan_id" not in self.test_data:
            self.log_result("Get Loan Repayments", False, "No loan ID available")
            return
        
        response = self.make_request("GET", f"/loans/{self.test_data['simple_loan_id']}/repayments")
        
        if response["success"]:
            repayments = response["data"]
            if isinstance(repayments, list) and len(repayments) == 2:
                total_repaid = sum(rep["amount"] for rep in repayments)
                if total_repaid == 10000.0:
                    self.log_result("Get Loan Repayments", True, f"Retrieved {len(repayments)} repayments totaling ₹{total_repaid}")
                else:
                    self.log_result("Get Loan Repayments", False, f"Total repayments: ₹{total_repaid}, expected ₹10000")
            else:
                self.log_result("Get Loan Repayments", False, f"Expected 2 repayments, got {len(repayments) if isinstance(repayments, list) else 'non-list'}")
        else:
            self.log_result("Get Loan Repayments", False, f"Status: {response['status_code']}")

    def test_individual_balance_updates(self):
        """Test if individual balances are correctly updated"""
        print("\n=== Testing Individual Balance Updates ===")
        
        # Test Rajesh's balance after loan repayment
        if "rajesh_id" in self.test_data:
            response = self.make_request("GET", f"/individuals/{self.test_data['rajesh_id']}")
            
            if response["success"]:
                rajesh = response["data"]
                # Rajesh has 2 remaining active loans: ₹11500 (fixed) + ₹11200 (rate) = ₹22700
                expected_credit = 22700.0
                
                if abs(rajesh["total_credit"] - expected_credit) < 0.01:
                    self.log_result("Rajesh Balance Update", True, f"Credit: ₹{rajesh['total_credit']}, Net: ₹{rajesh['net_balance']}")
                else:
                    self.log_result("Rajesh Balance Update", False, f"Expected credit ₹{expected_credit}, got ₹{rajesh['total_credit']}")
            else:
                self.log_result("Rajesh Balance Update", False, f"Status: {response['status_code']}")
        
        # Test Priya's balance (2 LENT + 1 BORROWED)
        if "priya_id" in self.test_data:
            response = self.make_request("GET", f"/individuals/{self.test_data['priya_id']}")
            
            if response["success"]:
                priya = response["data"]
                # Priya: Credit ₹8000 (5000+3000), Debit ₹2000, Net ₹6000
                expected_credit = 8000.0
                expected_debit = 2000.0
                expected_net = 6000.0
                
                if (abs(priya["total_credit"] - expected_credit) < 0.01 and
                    abs(priya["total_debit"] - expected_debit) < 0.01 and
                    abs(priya["net_balance"] - expected_net) < 0.01):
                    self.log_result("Priya Balance Update", True, f"Credit: ₹{priya['total_credit']}, Debit: ₹{priya['total_debit']}, Net: ₹{priya['net_balance']}")
                else:
                    self.log_result("Priya Balance Update", False, f"Expected C:₹{expected_credit} D:₹{expected_debit} N:₹{expected_net}, got C:₹{priya['total_credit']} D:₹{priya['total_debit']} N:₹{priya['net_balance']}")
            else:
                self.log_result("Priya Balance Update", False, f"Status: {response['status_code']}")

    def test_dashboard_stats(self):
        """Test GET /api/dashboard/stats"""
        print("\n=== Testing Dashboard Stats ===")
        
        response = self.make_request("GET", "/dashboard/stats")
        
        if response["success"]:
            stats = response["data"]
            required_fields = ["total_receivable", "total_payable", "net_position", "active_loans_count", "total_individuals"]
            
            if all(field in stats for field in required_fields):
                # We should have at least 4 active loans and 2 individuals
                if (stats["active_loans_count"] >= 4 and 
                    stats["total_individuals"] >= 2 and
                    stats["total_receivable"] > 0):
                    self.log_result("Dashboard Stats", True, f"Receivable: ₹{stats['total_receivable']}, Payable: ₹{stats['total_payable']}, Net: ₹{stats['net_position']}")
                else:
                    self.log_result("Dashboard Stats", False, f"Unexpected values: {stats}")
            else:
                self.log_result("Dashboard Stats", False, "Missing required fields")
        else:
            self.log_result("Dashboard Stats", False, f"Status: {response['status_code']}")

    def test_edge_cases(self):
        """Test edge cases and error handling"""
        print("\n=== Testing Edge Cases ===")
        
        # Test 1: Try to repay already paid loan
        if "simple_loan_id" in self.test_data:
            repayment_data = {
                "loan_id": self.test_data["simple_loan_id"],
                "amount": 100.0,
                "payment_date": datetime.now().isoformat(),
                "notes": "Trying to overpay"
            }
            
            response = self.make_request("POST", "/repayments", repayment_data)
            
            if response["status_code"] == 400:
                self.log_result("Overpay Prevention", True, "Correctly rejected overpayment")
            else:
                self.log_result("Overpay Prevention", False, f"Expected 400, got {response['status_code']}")
        
        # Test 2: Invalid individual ID
        response = self.make_request("GET", "/individuals/invalid_id_123")
        
        if response["status_code"] == 404 or response["status_code"] == 422:
            self.log_result("Invalid Individual ID", True, "Correctly handled invalid ID")
        else:
            self.log_result("Invalid Individual ID", False, f"Expected 404/422, got {response['status_code']}")
        
        # Test 3: Invalid loan ID
        response = self.make_request("GET", "/loans/invalid_loan_id_123")
        
        if response["status_code"] == 404 or response["status_code"] == 422:
            self.log_result("Invalid Loan ID", True, "Correctly handled invalid ID")
        else:
            self.log_result("Invalid Loan ID", False, f"Expected 404/422, got {response['status_code']}")

    def run_all_tests(self):
        """Run all tests in sequence"""
        print("🚀 Starting LenderTrack Backend API Tests")
        print(f"Backend URL: {BACKEND_URL}")
        print("=" * 60)
        
        # Run tests in logical order
        self.test_create_individual()
        self.test_get_individuals()
        self.test_get_individual_by_id()
        self.test_create_loans()
        self.test_create_multiple_loans_priya()
        self.test_get_loans()
        self.test_get_individual_loans()
        self.test_get_loan_by_id()
        self.test_repayments()
        self.test_get_loan_repayments()
        self.test_individual_balance_updates()
        self.test_dashboard_stats()
        self.test_edge_cases()
        
        # Print summary
        print("\n" + "=" * 60)
        print("🏁 TEST SUMMARY")
        print("=" * 60)
        print(f"✅ PASSED: {len(self.passed_tests)}")
        print(f"❌ FAILED: {len(self.failed_tests)}")
        
        if self.failed_tests:
            print("\nFailed Tests:")
            for test in self.failed_tests:
                print(f"  - {test}")
        
        if self.passed_tests:
            print(f"\nPassed Tests: {len(self.passed_tests)} total")
        
        return len(self.failed_tests) == 0

if __name__ == "__main__":
    tester = LenderTrackTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! Backend APIs are working correctly.")
        sys.exit(0)
    else:
        print(f"\n💥 {len(tester.failed_tests)} tests failed. Please check the issues above.")
        sys.exit(1)