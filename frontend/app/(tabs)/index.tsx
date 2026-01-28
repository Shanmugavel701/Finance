import React, { useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, RefreshControl } from 'react-native';
import { MaterialIcons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import useStore from '../../store/useStore';

export default function Dashboard() {
  const router = useRouter();
  const { dashboardStats, loading, fetchDashboardStats } = useStore();

  useEffect(() => {
    fetchDashboardStats();
  }, []);

  const onRefresh = () => {
    fetchDashboardStats();
  };

  const formatCurrency = (amount: number) => {
    return `₹${amount.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  };

  return (
    <ScrollView 
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={loading} onRefresh={onRefresh} tintColor="#4CAF50" />
      }
    >
      <View style={styles.header}>
        <Text style={styles.headerTitle}>LenderTrack</Text>
        <Text style={styles.headerSubtitle}>Your Personal Finance Ledger</Text>
      </View>

      <View style={styles.statsContainer}>
        <View style={[styles.statCard, styles.receivableCard]}>
          <MaterialIcons name="arrow-upward" size={32} color="#4CAF50" />
          <Text style={styles.statLabel}>To Receive</Text>
          <Text style={styles.statValue}>{formatCurrency(dashboardStats?.total_receivable || 0)}</Text>
          <Text style={styles.statSubtext}>Money Lent</Text>
        </View>

        <View style={[styles.statCard, styles.payableCard]}>
          <MaterialIcons name="arrow-downward" size={32} color="#FF5252" />
          <Text style={styles.statLabel}>To Pay</Text>
          <Text style={styles.statValue}>{formatCurrency(dashboardStats?.total_payable || 0)}</Text>
          <Text style={styles.statSubtext}>Money Borrowed</Text>
        </View>
      </View>

      <View style={styles.netPositionCard}>
        <Text style={styles.netLabel}>Net Position</Text>
        <Text style={[
          styles.netValue,
          { color: (dashboardStats?.net_position || 0) >= 0 ? '#4CAF50' : '#FF5252' }
        ]}>
          {formatCurrency(dashboardStats?.net_position || 0)}
        </Text>
        <Text style={styles.netSubtext}>
          {(dashboardStats?.net_position || 0) >= 0 ? 'You will receive more' : 'You need to pay more'}
        </Text>
      </View>

      <View style={styles.summaryContainer}>
        <View style={styles.summaryItem}>
          <MaterialIcons name="account-balance-wallet" size={24} color="#4CAF50" />
          <Text style={styles.summaryLabel}>Active Loans</Text>
          <Text style={styles.summaryValue}>{dashboardStats?.active_loans_count || 0}</Text>
        </View>

        <View style={styles.summaryItem}>
          <MaterialIcons name="people" size={24} color="#2196F3" />
          <Text style={styles.summaryLabel}>Total People</Text>
          <Text style={styles.summaryValue}>{dashboardStats?.total_individuals || 0}</Text>
        </View>
      </View>

      <View style={styles.actionContainer}>
        <TouchableOpacity 
          style={styles.actionButton}
          onPress={() => router.push('/add-individual')}
        >
          <MaterialIcons name="person-add" size={24} color="#fff" />
          <Text style={styles.actionButtonText}>Add Person</Text>
        </TouchableOpacity>

        <TouchableOpacity 
          style={[styles.actionButton, styles.secondaryButton]}
          onPress={() => router.push('/add-loan')}
        >
          <MaterialIcons name="add-circle" size={24} color="#fff" />
          <Text style={styles.actionButtonText}>Add Loan</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f0f1e',
  },
  header: {
    padding: 24,
    backgroundColor: '#1a1a2e',
    borderBottomLeftRadius: 24,
    borderBottomRightRadius: 24,
  },
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#999',
  },
  statsContainer: {
    flexDirection: 'row',
    padding: 16,
    gap: 16,
  },
  statCard: {
    flex: 1,
    backgroundColor: '#1a1a2e',
    borderRadius: 16,
    padding: 16,
    alignItems: 'center',
    borderWidth: 1,
  },
  receivableCard: {
    borderColor: '#4CAF50',
  },
  payableCard: {
    borderColor: '#FF5252',
  },
  statLabel: {
    fontSize: 12,
    color: '#999',
    marginTop: 8,
    marginBottom: 4,
  },
  statValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  statSubtext: {
    fontSize: 10,
    color: '#666',
  },
  netPositionCard: {
    marginHorizontal: 16,
    marginBottom: 16,
    backgroundColor: '#1a1a2e',
    borderRadius: 16,
    padding: 24,
    alignItems: 'center',
    borderWidth: 2,
    borderColor: '#2d2d44',
  },
  netLabel: {
    fontSize: 14,
    color: '#999',
    marginBottom: 8,
  },
  netValue: {
    fontSize: 32,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  netSubtext: {
    fontSize: 12,
    color: '#666',
  },
  summaryContainer: {
    flexDirection: 'row',
    paddingHorizontal: 16,
    gap: 16,
    marginBottom: 16,
  },
  summaryItem: {
    flex: 1,
    backgroundColor: '#1a1a2e',
    borderRadius: 16,
    padding: 16,
    alignItems: 'center',
  },
  summaryLabel: {
    fontSize: 12,
    color: '#999',
    marginTop: 8,
    marginBottom: 4,
    textAlign: 'center',
  },
  summaryValue: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
  },
  actionContainer: {
    flexDirection: 'row',
    paddingHorizontal: 16,
    gap: 16,
    marginBottom: 24,
  },
  actionButton: {
    flex: 1,
    backgroundColor: '#4CAF50',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  secondaryButton: {
    backgroundColor: '#2196F3',
  },
  actionButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
