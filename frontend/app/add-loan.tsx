import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, ScrollView, Alert, KeyboardAvoidingView, Platform } from 'react-native';
import { useRouter } from 'expo-router';
import { MaterialIcons } from '@expo/vector-icons';
import { KeyboardAwareScrollView } from 'react-native-keyboard-aware-scroll-view';
import useStore from '../store/useStore';

export default function AddLoan() {
  const router = useRouter();
  const { individuals, createLoan, fetchIndividuals, loading } = useStore();
  
  const [step, setStep] = useState(1);
  const [selectedIndividual, setSelectedIndividual] = useState<any>(null);
  const [loanType, setLoanType] = useState<'LENT' | 'BORROWED'>('LENT');
  const [principal, setPrincipal] = useState('');
  const [interestType, setInterestType] = useState<'NONE' | 'FIXED' | 'RATE'>('NONE');
  const [interestAmount, setInterestAmount] = useState('');
  const [interestRate, setInterestRate] = useState('');
  const [repaymentDays, setRepaymentDays] = useState('');
  const [installments, setInstallments] = useState('');
  const [installmentFrequency, setInstallmentFrequency] = useState<'DAILY' | 'WEEKLY' | 'MONTHLY'>('WEEKLY');
  const [notes, setNotes] = useState('');

  useEffect(() => {
    fetchIndividuals();
  }, []);

  const handleNext = () => {
    if (step === 1 && !selectedIndividual) {
      Alert.alert('Error', 'Please select a person');
      return;
    }
    if (step === 2 && !principal) {
      Alert.alert('Error', 'Please enter the principal amount');
      return;
    }
    if (step === 3 && interestType === 'FIXED' && !interestAmount) {
      Alert.alert('Error', 'Please enter the interest amount');
      return;
    }
    if (step === 3 && interestType === 'RATE' && !interestRate) {
      Alert.alert('Error', 'Please enter the interest rate');
      return;
    }
    setStep(step + 1);
  };

  const handleSubmit = async () => {
    try {
      const loanData: any = {
        individual_id: selectedIndividual.id,
        loan_type: loanType,
        principal: parseFloat(principal),
        interest_type: interestType,
        start_date: new Date().toISOString(),
        notes: notes.trim() || null,
      };

      if (interestType === 'FIXED') {
        loanData.interest_amount = parseFloat(interestAmount);
      } else if (interestType === 'RATE') {
        loanData.interest_rate = parseFloat(interestRate);
      }

      if (repaymentDays) {
        loanData.repayment_period_days = parseInt(repaymentDays);
      }

      if (installments) {
        loanData.installments = parseInt(installments);
        loanData.installment_frequency = installmentFrequency;
      }

      await createLoan(loanData);
      Alert.alert('Success', 'Loan added successfully');
      router.back();
    } catch (error: any) {
      Alert.alert('Error', error.message || 'Failed to add loan');
    }
  };

  const formatCurrency = (amount: number) => {
    return `₹${amount.toLocaleString('en-IN')}`;
  };

  const calculateTotal = () => {
    const principalValue = parseFloat(principal) || 0;
    if (interestType === 'FIXED') {
      return principalValue + (parseFloat(interestAmount) || 0);
    } else if (interestType === 'RATE' && repaymentDays) {
      const rate = parseFloat(interestRate) || 0;
      const days = parseInt(repaymentDays) || 0;
      const interest = principalValue * rate * (days / 365) / 100;
      return principalValue + interest;
    }
    return principalValue;
  };

  const renderStep1 = () => (
    <View style={styles.stepContainer}>
      <Text style={styles.stepTitle}>Select Person</Text>
      <Text style={styles.stepSubtitle}>Who is this loan for?</Text>

      <View style={styles.typeSelector}>
        <TouchableOpacity
          style={[styles.typeButton, loanType === 'LENT' && styles.typeButtonActive]}
          onPress={() => setLoanType('LENT')}
        >
          <MaterialIcons name="arrow-upward" size={24} color={loanType === 'LENT' ? '#fff' : '#999'} />
          <Text style={[styles.typeButtonText, loanType === 'LENT' && styles.typeButtonTextActive]}>
            Money Lent
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.typeButton, loanType === 'BORROWED' && styles.typeButtonActive]}
          onPress={() => setLoanType('BORROWED')}
        >
          <MaterialIcons name="arrow-downward" size={24} color={loanType === 'BORROWED' ? '#fff' : '#999'} />
          <Text style={[styles.typeButtonText, loanType === 'BORROWED' && styles.typeButtonTextActive]}>
            Money Borrowed
          </Text>
        </TouchableOpacity>
      </View>

      <ScrollView style={styles.individualList}>
        {individuals.map((individual) => (
          <TouchableOpacity
            key={individual.id}
            style={[
              styles.individualItem,
              selectedIndividual?.id === individual.id && styles.individualItemActive,
            ]}
            onPress={() => setSelectedIndividual(individual)}
          >
            <View style={styles.individualAvatar}>
              <MaterialIcons name="person" size={24} color="#fff" />
            </View>
            <View style={styles.individualItemInfo}>
              <Text style={styles.individualItemName}>{individual.name}</Text>
              {individual.phone && (
                <Text style={styles.individualItemPhone}>{individual.phone}</Text>
              )}
            </View>
            {selectedIndividual?.id === individual.id && (
              <MaterialIcons name="check-circle" size={24} color="#4CAF50" />
            )}
          </TouchableOpacity>
        ))}
      </ScrollView>

      {individuals.length === 0 && (
        <View style={styles.emptyState}>
          <Text style={styles.emptyText}>No people added yet</Text>
          <TouchableOpacity
            style={styles.addPersonButton}
            onPress={() => router.push('/add-individual')}
          >
            <MaterialIcons name="person-add" size={20} color="#fff" />
            <Text style={styles.addPersonButtonText}>Add Person First</Text>
          </TouchableOpacity>
        </View>
      )}
    </View>
  );

  const renderStep2 = () => (
    <View style={styles.stepContainer}>
      <Text style={styles.stepTitle}>Loan Amount</Text>
      <Text style={styles.stepSubtitle}>Enter the principal amount</Text>

      <View style={styles.inputGroup}>
        <Text style={styles.label}>Principal Amount (₹) *</Text>
        <TextInput
          style={styles.input}
          value={principal}
          onChangeText={setPrincipal}
          placeholder="10000"
          placeholderTextColor="#666"
          keyboardType="decimal-pad"
        />
      </View>
    </View>
  );

  const renderStep3 = () => (
    <View style={styles.stepContainer}>
      <Text style={styles.stepTitle}>Interest Details</Text>
      <Text style={styles.stepSubtitle}>Is there any interest on this loan?</Text>

      <View style={styles.interestTypeSelector}>
        <TouchableOpacity
          style={[styles.interestTypeButton, interestType === 'NONE' && styles.interestTypeButtonActive]}
          onPress={() => setInterestType('NONE')}
        >
          <Text style={[styles.interestTypeText, interestType === 'NONE' && styles.interestTypeTextActive]}>
            No Interest
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.interestTypeButton, interestType === 'FIXED' && styles.interestTypeButtonActive]}
          onPress={() => setInterestType('FIXED')}
        >
          <Text style={[styles.interestTypeText, interestType === 'FIXED' && styles.interestTypeTextActive]}>
            Fixed Amount
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.interestTypeButton, interestType === 'RATE' && styles.interestTypeButtonActive]}
          onPress={() => setInterestType('RATE')}
        >
          <Text style={[styles.interestTypeText, interestType === 'RATE' && styles.interestTypeTextActive]}>
            Interest Rate
          </Text>
        </TouchableOpacity>
      </View>

      {interestType === 'FIXED' && (
        <View style={styles.inputGroup}>
          <Text style={styles.label}>Interest Amount (₹) *</Text>
          <TextInput
            style={styles.input}
            value={interestAmount}
            onChangeText={setInterestAmount}
            placeholder="1000"
            placeholderTextColor="#666"
            keyboardType="decimal-pad"
          />
        </View>
      )}

      {interestType === 'RATE' && (
        <View style={styles.inputGroup}>
          <Text style={styles.label}>Interest Rate (% per annum) *</Text>
          <TextInput
            style={styles.input}
            value={interestRate}
            onChangeText={setInterestRate}
            placeholder="12"
            placeholderTextColor="#666"
            keyboardType="decimal-pad"
          />
        </View>
      )}
    </View>
  );

  const renderStep4 = () => (
    <View style={styles.stepContainer}>
      <Text style={styles.stepTitle}>Repayment Schedule</Text>
      <Text style={styles.stepSubtitle}>Configure repayment details (optional)</Text>

      <View style={styles.inputGroup}>
        <Text style={styles.label}>Repayment Period (days)</Text>
        <TextInput
          style={styles.input}
          value={repaymentDays}
          onChangeText={setRepaymentDays}
          placeholder="90"
          placeholderTextColor="#666"
          keyboardType="number-pad"
        />
        <Text style={styles.hint}>Leave empty for open-ended loan</Text>
      </View>

      <View style={styles.inputGroup}>
        <Text style={styles.label}>Number of Installments</Text>
        <TextInput
          style={styles.input}
          value={installments}
          onChangeText={setInstallments}
          placeholder="10"
          placeholderTextColor="#666"
          keyboardType="number-pad"
        />
        <Text style={styles.hint}>Leave empty for lump sum payment</Text>
      </View>

      {installments && (
        <View style={styles.inputGroup}>
          <Text style={styles.label}>Installment Frequency</Text>
          <View style={styles.frequencySelector}>
            {['DAILY', 'WEEKLY', 'MONTHLY'].map((freq) => (
              <TouchableOpacity
                key={freq}
                style={[
                  styles.frequencyButton,
                  installmentFrequency === freq && styles.frequencyButtonActive,
                ]}
                onPress={() => setInstallmentFrequency(freq as any)}
              >
                <Text
                  style={[
                    styles.frequencyButtonText,
                    installmentFrequency === freq && styles.frequencyButtonTextActive,
                  ]}
                >
                  {freq}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>
      )}

      <View style={styles.inputGroup}>
        <Text style={styles.label}>Notes</Text>
        <TextInput
          style={[styles.input, styles.textArea]}
          value={notes}
          onChangeText={setNotes}
          placeholder="Add any notes or remarks"
          placeholderTextColor="#666"
          multiline
          numberOfLines={3}
        />
      </View>
    </View>
  );

  const renderStep5 = () => (
    <View style={styles.stepContainer}>
      <Text style={styles.stepTitle}>Review & Confirm</Text>
      <Text style={styles.stepSubtitle}>Please review the loan details</Text>

      <View style={styles.reviewCard}>
        <View style={styles.reviewRow}>
          <Text style={styles.reviewLabel}>Person:</Text>
          <Text style={styles.reviewValue}>{selectedIndividual?.name}</Text>
        </View>
        <View style={styles.reviewRow}>
          <Text style={styles.reviewLabel}>Loan Type:</Text>
          <Text style={[styles.reviewValue, { color: loanType === 'LENT' ? '#4CAF50' : '#FF5252' }]}>
            {loanType === 'LENT' ? 'Money Lent' : 'Money Borrowed'}
          </Text>
        </View>
        <View style={styles.reviewRow}>
          <Text style={styles.reviewLabel}>Principal:</Text>
          <Text style={styles.reviewValue}>{formatCurrency(parseFloat(principal) || 0)}</Text>
        </View>
        {interestType !== 'NONE' && (
          <View style={styles.reviewRow}>
            <Text style={styles.reviewLabel}>Interest:</Text>
            <Text style={styles.reviewValue}>
              {interestType === 'FIXED'
                ? formatCurrency(parseFloat(interestAmount) || 0)
                : `${interestRate}% p.a.`}
            </Text>
          </View>
        )}
        <View style={[styles.reviewRow, styles.totalRow]}>
          <Text style={styles.reviewLabel}>Total Amount:</Text>
          <Text style={styles.reviewTotal}>{formatCurrency(calculateTotal())}</Text>
        </View>
        {repaymentDays && (
          <View style={styles.reviewRow}>
            <Text style={styles.reviewLabel}>Repayment Period:</Text>
            <Text style={styles.reviewValue}>{repaymentDays} days</Text>
          </View>
        )}
        {installments && (
          <View style={styles.reviewRow}>
            <Text style={styles.reviewLabel}>Installments:</Text>
            <Text style={styles.reviewValue}>
              {installments} x {installmentFrequency}
            </Text>
          </View>
        )}
        {notes && (
          <View style={styles.reviewRow}>
            <Text style={styles.reviewLabel}>Notes:</Text>
            <Text style={[styles.reviewValue, styles.notesValue]}>{notes}</Text>
          </View>
        )}
      </View>
    </View>
  );

  return (
    <KeyboardAvoidingView style={styles.container} behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
      <View style={styles.progressContainer}>
        {[1, 2, 3, 4, 5].map((s) => (
          <View key={s} style={[styles.progressDot, step >= s && styles.progressDotActive]} />
        ))}
      </View>

      <KeyboardAwareScrollView style={styles.scrollView}>
        {step === 1 && renderStep1()}
        {step === 2 && renderStep2()}
        {step === 3 && renderStep3()}
        {step === 4 && renderStep4()}
        {step === 5 && renderStep5()}
      </KeyboardAwareScrollView>

      <View style={styles.buttonContainer}>
        {step > 1 && (
          <TouchableOpacity style={styles.backButton} onPress={() => setStep(step - 1)}>
            <MaterialIcons name="arrow-back" size={24} color="#fff" />
            <Text style={styles.backButtonText}>Back</Text>
          </TouchableOpacity>
        )}
        {step < 5 && (
          <TouchableOpacity
            style={[styles.nextButton, step === 1 && styles.fullWidthButton]}
            onPress={handleNext}
          >
            <Text style={styles.nextButtonText}>Next</Text>
            <MaterialIcons name="arrow-forward" size={24} color="#fff" />
          </TouchableOpacity>
        )}
        {step === 5 && (
          <TouchableOpacity
            style={[styles.submitButton, loading && styles.disabledButton]}
            onPress={handleSubmit}
            disabled={loading}
          >
            <MaterialIcons name="check" size={24} color="#fff" />
            <Text style={styles.submitButtonText}>{loading ? 'Creating...' : 'Create Loan'}</Text>
          </TouchableOpacity>
        )}
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f0f1e',
  },
  progressContainer: {
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    padding: 16,
    gap: 8,
    backgroundColor: '#1a1a2e',
  },
  progressDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: '#2d2d44',
  },
  progressDotActive: {
    backgroundColor: '#4CAF50',
    width: 32,
  },
  scrollView: {
    flex: 1,
  },
  stepContainer: {
    padding: 24,
  },
  stepTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 8,
  },
  stepSubtitle: {
    fontSize: 14,
    color: '#999',
    marginBottom: 24,
  },
  typeSelector: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 24,
  },
  typeButton: {
    flex: 1,
    backgroundColor: '#1a1a2e',
    borderWidth: 2,
    borderColor: '#2d2d44',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    gap: 8,
  },
  typeButtonActive: {
    borderColor: '#4CAF50',
    backgroundColor: '#1e3a1e',
  },
  typeButtonText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#999',
  },
  typeButtonTextActive: {
    color: '#fff',
  },
  individualList: {
    maxHeight: 400,
  },
  individualItem: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#1a1a2e',
    borderWidth: 1,
    borderColor: '#2d2d44',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
  },
  individualItemActive: {
    borderColor: '#4CAF50',
    backgroundColor: '#1e3a1e',
  },
  individualAvatar: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: '#2d2d44',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 12,
  },
  individualItemInfo: {
    flex: 1,
  },
  individualItemName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 4,
  },
  individualItemPhone: {
    fontSize: 12,
    color: '#999',
  },
  emptyState: {
    alignItems: 'center',
    padding: 32,
  },
  emptyText: {
    fontSize: 16,
    color: '#999',
    marginBottom: 16,
  },
  addPersonButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#4CAF50',
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 24,
    gap: 8,
  },
  addPersonButtonText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: 'bold',
  },
  inputGroup: {
    marginBottom: 24,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#1a1a2e',
    borderWidth: 1,
    borderColor: '#2d2d44',
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    color: '#fff',
  },
  textArea: {
    height: 80,
    textAlignVertical: 'top',
  },
  hint: {
    fontSize: 12,
    color: '#666',
    marginTop: 8,
  },
  interestTypeSelector: {
    flexDirection: 'row',
    gap: 8,
    marginBottom: 24,
  },
  interestTypeButton: {
    flex: 1,
    backgroundColor: '#1a1a2e',
    borderWidth: 1,
    borderColor: '#2d2d44',
    borderRadius: 12,
    padding: 12,
    alignItems: 'center',
  },
  interestTypeButtonActive: {
    borderColor: '#4CAF50',
    backgroundColor: '#1e3a1e',
  },
  interestTypeText: {
    fontSize: 12,
    color: '#999',
    fontWeight: '600',
  },
  interestTypeTextActive: {
    color: '#fff',
  },
  frequencySelector: {
    flexDirection: 'row',
    gap: 8,
  },
  frequencyButton: {
    flex: 1,
    backgroundColor: '#1a1a2e',
    borderWidth: 1,
    borderColor: '#2d2d44',
    borderRadius: 12,
    padding: 12,
    alignItems: 'center',
  },
  frequencyButtonActive: {
    borderColor: '#4CAF50',
    backgroundColor: '#1e3a1e',
  },
  frequencyButtonText: {
    fontSize: 11,
    color: '#999',
    fontWeight: '600',
  },
  frequencyButtonTextActive: {
    color: '#fff',
  },
  reviewCard: {
    backgroundColor: '#1a1a2e',
    borderRadius: 16,
    padding: 20,
    borderWidth: 1,
    borderColor: '#2d2d44',
  },
  reviewRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 16,
  },
  reviewLabel: {
    fontSize: 14,
    color: '#999',
  },
  reviewValue: {
    fontSize: 14,
    fontWeight: '600',
    color: '#fff',
    flex: 1,
    textAlign: 'right',
  },
  notesValue: {
    fontSize: 12,
  },
  totalRow: {
    borderTopWidth: 1,
    borderTopColor: '#2d2d44',
    paddingTop: 16,
    marginTop: 8,
  },
  reviewTotal: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#4CAF50',
  },
  buttonContainer: {
    flexDirection: 'row',
    padding: 16,
    gap: 12,
    borderTopWidth: 1,
    borderTopColor: '#2d2d44',
  },
  backButton: {
    flex: 1,
    backgroundColor: '#2d2d44',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  backButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  nextButton: {
    flex: 2,
    backgroundColor: '#4CAF50',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  nextButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  fullWidthButton: {
    flex: 1,
  },
  submitButton: {
    flex: 1,
    backgroundColor: '#4CAF50',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  submitButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  disabledButton: {
    opacity: 0.5,
  },
});
