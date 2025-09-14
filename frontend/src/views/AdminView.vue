<template>
  <div class="admin-view">
    <div class="header">
      <h1>Admin Dashboard</h1>
      <p class="subtitle">Manage users, bonds, transactions, and pools.</p>
    </div>

    <div class="admin-section card">
      <h2>All Transactions</h2>
      <div class="table-container">
        <table v-if="trades.length > 0">
          <thead>
            <tr>
              <th>Date</th>
              <th>Bond</th>
              <th>Buyer</th>
              <th>Seller</th>
              <th>Quantity</th>
              <th>Price</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="trade in trades" :key="trade.id">
              <td>{{ new Date(trade.executed_at).toLocaleString() }}</td>
              <td>{{ trade.bond_name }} ({{ trade.bond_isin }})</td>
              <td>{{ trade.buyer_email }}</td>
              <td>{{ trade.seller_email }}</td>
              <td>{{ trade.quantity.toLocaleString('en-IN') }}</td>
              <td>₹{{ trade.price.toLocaleString('en-IN') }}</td>
            </tr>
          </tbody>
        </table>
        <p v-else>No transactions have been executed yet.</p>
      </div>
    </div>

    <div class="admin-section card">
      <h2>Manage Bonds</h2>
      <form @submit.prevent="createBond" class="bond-form">
        <h3>Add New Bond</h3>
        <input v-model="newBond.isin" placeholder="ISIN" required />
        <input v-model="newBond.name" placeholder="Bond Name" required />
        <input v-model="newBond.issuer" placeholder="Issuer" required />
        <input v-model.number="newBond.face_value" type="number" placeholder="Face Value" required />
        <input v-model.number="newBond.coupon_rate" type="number" step="0.01" placeholder="Coupon Rate" required />
        <input v-model="newBond.maturity_date" type="date" placeholder="Maturity Date" required />
        <input v-model="newBond.credit_rating" placeholder="Credit Rating" />
        <button type="submit">Add and Deploy Bond</button>
      </form>
      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>ISIN</th>
              <th>Name</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="bond in bonds" :key="bond.isin">
              <td>{{ bond.isin }}</td>
              <td>{{ bond.name }}</td>
              <td class="actions-cell">
                <button v-if="!bondHasPool(bond.isin)" @click="createPool(bond.isin)" class="btn-success">
                  Create Pool
                </button>
                <span v-else class="pool-exists">Pool Exists</span>
                <button @click="deleteBond(bond.isin)" class="btn-danger">Delete</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

     <div class="admin-section card">
      <h2>Manage Users</h2>
       <form @submit.prevent="createUser" class="user-form">
        <h3>Add New User</h3>
        <input v-model="newUser.email" type="email" placeholder="User Email" required />
        <input v-model="newUser.password" type="password" placeholder="Password" required />
        <input v-model="newUser.blockchain_address" placeholder="Blockchain Address (Optional)" />
        <button type="submit">Add User & Create Wallet</button>
      </form>
      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Email</th>
              <th>KYC Status</th>
              <th>Is Admin</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.id">
              <td>{{ user.id }}</td>
              <td>{{ user.email }}</td>
              <td>
                <select v-model="user.kyc_status" @change="updateKycStatus(user.id, $event.target.value)">
                  <option value="pending">Pending</option>
                  <option value="validated">Validated</option>
                  <option value="rejected">Rejected</option>
                </select>
              </td>
              <td>{{ user.is_admin }}</td>
              <td>
                <button @click="deleteUser(user.id)" :disabled="auth.user && auth.user.id === user.id" class="btn-danger">
                  Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '@/services/api';
import { useAuthStore } from '@/stores/auth';

const auth = useAuthStore();
const users = ref([]);
const bonds = ref([]);
const trades = ref([]);
const pools = ref([]);

const newBond = ref({
  isin: '', name: '', issuer: '', face_value: 100000,
  coupon_rate: 7.5, maturity_date: '', credit_rating: 'AAA'
});
const newUser = ref({ email: '', password: '', blockchain_address: '' });

async function fetchAllData() {
  try {
    const [usersRes, bondsRes, tradesRes, poolsRes] = await Promise.all([
      api.get('/admin/users'), api.get('/bonds/'),
      api.get('/admin/trades'), api.get('/pools/')
    ]);
    users.value = usersRes.data;
    bonds.value = bondsRes.data;
    trades.value = tradesRes.data;
    pools.value = poolsRes.data;
  } catch (error) { console.error("Failed to fetch admin data:", error); }
}
function bondHasPool(isin) { return pools.value.some(pool => pool.bond_isin === isin); }
async function createUser() {
  try {
    await api.post('/admin/users', newUser.value);
    alert('User created!');
    Object.assign(newUser.value, { email: '', password: '', blockchain_address: '' });
    fetchAllData();
  } catch (error) { alert(`Error: ${error.response?.data?.detail || 'Failed'}`); }
}
async function createBond() {
  try {
    await api.post('/admin/bonds', newBond.value);
    alert('Bond created!');
    Object.assign(newBond.value, { isin: '', name: '', issuer: '', face_value: 100000, coupon_rate: 7.5, maturity_date: '', credit_rating: 'AAA' });
    fetchAllData();
  } catch (error) { alert(`Error: ${error.response?.data?.detail || 'Failed'}`); }
}
async function createPool(isin) {
  if (confirm(`Create pool for ${isin}?`)) {
    try {
      const res = await api.post('/admin/pools', { bond_isin: isin });
      alert(`Pool created! Address: ${res.data.pair_address}`);
      fetchAllData();
    } catch (error) { alert(`Error: ${error.response?.data?.detail || 'Failed'}`); }
  }
}
async function deleteBond(isin) {
  if (confirm(`Delete bond ${isin}?`)) {
    try {
      await api.delete(`/admin/bonds/${isin}`);
      alert('Bond deleted!');
      fetchAllData();
    } catch (error) { alert(`Error: ${error.response?.data?.detail || 'Failed'}`); }
  }
}
async function deleteUser(userId) {
  if (confirm(`Delete user ${userId}?`)) {
    try {
      await api.delete(`/admin/users/${userId}`);
      alert('User deleted!');
      fetchAllData();
    } catch (error) { alert(`Error: ${error.response?.data?.detail || 'Failed'}`); }
  }
}
async function updateKycStatus(userId, newStatus) {
  try {
    await api.put(`/admin/users/${userId}/kyc`, { kyc_status: newStatus });
    alert(`User KYC updated to ${newStatus}`);
    fetchAllData();
  } catch (error) {
    alert(`Error: ${error.response?.data?.detail || 'Failed'}`);
    fetchAllData(); // Re-fetch to revert optimistic UI
  }
}
onMounted(fetchAllData);
</script>

<style scoped>
.header { margin-bottom: calc(var(--spacing-unit) * 2); }
h1 { margin-bottom: 0.25rem; }
.subtitle { font-size: 1.1rem; color: var(--color-text-secondary); }
.admin-section { margin-bottom: calc(var(--spacing-unit) * 1.5); }
h3 { margin-top: 0; color: var(--color-primary); border-bottom: 1px solid var(--color-border); padding-bottom: 0.5rem; margin-bottom: 1.5rem; }
.bond-form, .user-form { display: grid; gap: 1rem; margin-bottom: 2rem; }
.bond-form { grid-template-columns: 1fr 1fr; }
.user-form { grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); }
.bond-form button, .user-form button { grid-column: 1 / -1; }
.actions-cell { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.actions-cell button { padding: 5px 10px; font-size: 0.875rem; }
.pool-exists { font-size: 0.9em; color: var(--color-text-secondary); font-style: italic; }
</style>