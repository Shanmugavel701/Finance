import React, { useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, TouchableOpacity, RefreshControl } from 'react-native';
import { MaterialIcons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import useStore from '../../store/useStore';

export default function Individuals() {
  const router = useRouter();
  const { individuals, loading, fetchIndividuals } = useStore();

  useEffect(() => {
    fetchIndividuals();
  }, []);

  const onRefresh = () => {
    fetchIndividuals();
  };

  const formatCurrency = (amount: number) => {
    return `₹${amount.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  };

  const renderIndividualItem = ({ item }: any) => {
    const isReceivable = item.net_balance > 0;
    const isPayable = item.net_balance < 0;

    return (
      <TouchableOpacity 
        style={styles.individualCard}
        onPress={() => router.push(`/individual-detail?id=${item.id}`)}
      >
        <View style={styles.avatarContainer}>
          <MaterialIcons name="person" size={32} color="#fff" />
        </View>
        <View style={styles.individualInfo}>
          <Text style={styles.individualName}>{item.name}</Text>
          {item.phone && (
            <Text style={styles.individualPhone}>{item.phone}</Text>
          )}
          <View style={styles.balanceContainer}>
            {item.total_credit > 0 && (
              <View style={styles.balanceItem}>
                <MaterialIcons name="arrow-upward" size={12} color="#4CAF50" />
                <Text style={styles.creditText}>{formatCurrency(item.total_credit)}</Text>
              </View>
            )}
            {item.total_debit > 0 && (
              <View style={styles.balanceItem}>
                <MaterialIcons name="arrow-downward" size={12} color="#FF5252" />
                <Text style={styles.debitText}>{formatCurrency(item.total_debit)}</Text>
              </View>
            )}
          </View>
        </View>
        <View style={styles.netBalanceContainer}>
          <Text style={styles.netBalanceLabel}>Net</Text>
          <Text style={[
            styles.netBalanceValue,
            { color: isReceivable ? '#4CAF50' : isPayable ? '#FF5252' : '#999' }
          ]}>
            {formatCurrency(Math.abs(item.net_balance))}
          </Text>
          <Text style={styles.netBalanceType}>
            {isReceivable ? 'Receive' : isPayable ? 'Pay' : 'Settled'}
          </Text>
        </View>
      </TouchableOpacity>
    );
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <View>
          <Text style={styles.headerTitle}>People</Text>
          <Text style={styles.headerSubtitle}>Manage your contacts</Text>
        </View>
        <TouchableOpacity 
          style={styles.addButton}
          onPress={() => router.push('/add-individual')}
        >
          <MaterialIcons name="person-add" size={24} color="#fff" />
        </TouchableOpacity>
      </View>

      <FlatList
        data={individuals}
        renderItem={renderIndividualItem}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.listContainer}
        refreshControl={
          <RefreshControl refreshing={loading} onRefresh={onRefresh} tintColor="#4CAF50" />
        }
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <MaterialIcons name="people-outline" size={64} color="#666" />
            <Text style={styles.emptyText}>No people added yet</Text>
            <Text style={styles.emptySubtext}>Add your first contact to start tracking</Text>
            <TouchableOpacity 
              style={styles.emptyButton}
              onPress={() => router.push('/add-individual')}
            >
              <MaterialIcons name="add" size={24} color="#fff" />
              <Text style={styles.emptyButtonText}>Add Person</Text>
            </TouchableOpacity>
          </View>
        }
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f0f1e',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 24,
    backgroundColor: '#1a1a2e',
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#999',
  },
  addButton: {
    backgroundColor: '#4CAF50',
    width: 48,
    height: 48,
    borderRadius: 24,
    alignItems: 'center',
    justifyContent: 'center',
  },
  listContainer: {
    padding: 16,
  },
  individualCard: {
    flexDirection: 'row',
    backgroundColor: '#1a1a2e',
    borderRadius: 16,
    padding: 16,
    marginBottom: 12,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#2d2d44',
  },
  avatarContainer: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: '#2d2d44',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 16,
  },
  individualInfo: {
    flex: 1,
  },
  individualName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  individualPhone: {
    fontSize: 12,
    color: '#999',
    marginBottom: 8,
  },
  balanceContainer: {
    flexDirection: 'row',
    gap: 12,
  },
  balanceItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  creditText: {
    fontSize: 12,
    color: '#4CAF50',
    fontWeight: '600',
  },
  debitText: {
    fontSize: 12,
    color: '#FF5252',
    fontWeight: '600',
  },
  netBalanceContainer: {
    alignItems: 'flex-end',
  },
  netBalanceLabel: {
    fontSize: 10,
    color: '#999',
    marginBottom: 2,
  },
  netBalanceValue: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 2,
  },
  netBalanceType: {
    fontSize: 10,
    color: '#999',
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 64,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginTop: 16,
    marginBottom: 8,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#999',
    marginBottom: 24,
  },
  emptyButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#4CAF50',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 24,
    gap: 8,
  },
  emptyButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
