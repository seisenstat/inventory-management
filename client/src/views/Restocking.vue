<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div class="card budget-card">
      <label class="budget-label" for="budget-slider">{{ t('restocking.budget') }}</label>
      <div class="budget-readout">{{ currencySymbol }}{{ budget.toLocaleString() }}</div>
      <input
        id="budget-slider"
        v-model.number="budget"
        type="range"
        min="0"
        max="150000"
        step="1000"
        class="budget-slider"
      />
    </div>

    <div v-if="confirmation" class="confirmation">
      {{ t('restocking.orderPlaced', { orderNumber: confirmation.order_number }) }}
      <router-link to="/orders">{{ t('restocking.viewOrders') }}</router-link>
    </div>
    <div v-if="submitError" class="error">{{ submitError }}</div>

    <div v-if="loading && !recommendation" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else-if="recommendation" :class="{ stale: loading }">
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommendedItems') }} ({{ recommendation.items.length }})</h3>
        </div>
        <div v-if="recommendation.items.length === 0" class="empty-state">{{ t('restocking.noItems') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.name') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th class="num">{{ t('restocking.table.quantity') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineCost') }}</th>
                <th class="num">{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in recommendation.items" :key="item.sku">
                <td><strong>{{ item.sku }}</strong></td>
                <td>{{ translateProductName(item.name) }}</td>
                <td>
                  <span :class="['badge', item.trend]">{{ trendLabel(item.trend) }}</span>
                </td>
                <td class="num">{{ item.quantity.toLocaleString() }}</td>
                <td class="num">{{ currencySymbol }}{{ item.unit_cost.toLocaleString() }}</td>
                <td class="num">{{ currencySymbol }}{{ item.line_cost.toLocaleString() }}</td>
                <td class="num">{{ t('restocking.days', { count: item.lead_time_days }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="card summary-card">
        <div class="summary-figures">
          <div>
            <div class="summary-label">{{ t('restocking.totalCost') }}</div>
            <div class="summary-value">{{ currencySymbol }}{{ recommendation.total_cost.toLocaleString() }}</div>
          </div>
          <div>
            <div class="summary-label">{{ t('restocking.remainingBudget') }}</div>
            <div class="summary-value">{{ currencySymbol }}{{ recommendation.remaining_budget.toLocaleString() }}</div>
          </div>
        </div>
        <button class="place-order" :disabled="!canPlaceOrder" @click="placeOrder">
          {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'

const { t, currentCurrency, translateProductName } = useI18n()

const currencySymbol = computed(() => (currentCurrency.value === 'JPY' ? '¥' : '$'))

const budget = ref(50000)
const recommendation = ref(null)
const loading = ref(false)
const error = ref(null)
const submitting = ref(false)
const submitError = ref(null)
const confirmation = ref(null)

const canPlaceOrder = computed(
  () => !!recommendation.value && recommendation.value.items.length > 0 && !submitting.value
)

const trendLabel = (trend) => {
  const key = `trends.${trend}`
  const label = t(key)
  return label === key ? trend : label
}

// Prefer the backend's { detail } message; detail may be a string or a validation array
const extractError = (err, fallback) => {
  const detail = err?.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map(d => d.msg).join('; ')
  return fallback
}

// Guards against out-of-order responses: only the latest request may update state
let requestId = 0

const loadRecommendations = async () => {
  const id = ++requestId
  loading.value = true
  error.value = null
  try {
    const data = await api.getRestockRecommendations(budget.value)
    if (id !== requestId) return
    recommendation.value = data
  } catch (err) {
    if (id !== requestId) return
    error.value = extractError(err, t('restocking.loadError'))
    console.error(err)
  } finally {
    if (id === requestId) loading.value = false
  }
}

// Debounce slider changes so dragging does not fire a request per step
let debounceTimer = null
watch(budget, () => {
  confirmation.value = null
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(loadRecommendations, 300)
})

const placeOrder = async () => {
  if (!canPlaceOrder.value) return
  submitting.value = true
  submitError.value = null
  confirmation.value = null
  try {
    const items = recommendation.value.items.map(i => ({ sku: i.sku, quantity: i.quantity }))
    confirmation.value = await api.submitRestockOrder(items)
    // Stock/recommendations may have changed after ordering
    clearTimeout(debounceTimer)
    await loadRecommendations()
  } catch (err) {
    submitError.value = extractError(err, t('restocking.submitError'))
    console.error(err)
  } finally {
    submitting.value = false
  }
}

onMounted(loadRecommendations)
onBeforeUnmount(() => clearTimeout(debounceTimer))
</script>

<style scoped>
.budget-card {
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.budget-label {
  display: block;
  font-size: 0.875rem;
  color: #64748b;
  margin-bottom: 0.25rem;
}

.budget-readout {
  font-size: 1.75rem;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 0.75rem;
}

.budget-slider {
  width: 100%;
}

.confirmation {
  padding: 0.75rem 1rem;
  margin-bottom: 1rem;
  border: 1px solid #bbf7d0;
  background: #f0fdf4;
  color: #166534;
  border-radius: 8px;
}

.confirmation a {
  margin-left: 0.5rem;
  font-weight: 600;
  color: #166534;
}

.stale {
  opacity: 0.6;
  transition: opacity 0.15s;
}

.num {
  text-align: right;
}

.empty-state {
  padding: 2rem;
  text-align: center;
  color: #64748b;
}

.summary-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1.5rem;
  padding: 1.25rem 1.5rem;
  margin-top: 1.5rem;
}

.summary-figures {
  display: flex;
  gap: 3rem;
}

.summary-label {
  font-size: 0.875rem;
  color: #64748b;
}

.summary-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #0f172a;
}

.place-order {
  padding: 0.625rem 1.5rem;
  border: none;
  border-radius: 6px;
  background: #0f172a;
  color: white;
  font-weight: 600;
  cursor: pointer;
}

.place-order:disabled {
  background: #e2e8f0;
  color: #64748b;
  cursor: not-allowed;
}
</style>
