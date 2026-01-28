import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

export default function RootLayout() {
  return (
    <>
      <StatusBar style="light" />
      <Stack screenOptions={{
        headerStyle: {
          backgroundColor: '#1a1a2e',
        },
        headerTintColor: '#fff',
        headerTitleStyle: {
          fontWeight: 'bold',
        },
      }}>
        <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
        <Stack.Screen name="add-individual" options={{ title: 'Add Individual', presentation: 'modal' }} />
        <Stack.Screen name="add-loan" options={{ title: 'Add Loan', presentation: 'modal' }} />
        <Stack.Screen name="individual-detail" options={{ title: 'Individual Details' }} />
        <Stack.Screen name="loan-detail" options={{ title: 'Loan Details' }} />
        <Stack.Screen name="add-repayment" options={{ title: 'Record Payment', presentation: 'modal' }} />
      </Stack>
    </>
  );
}
