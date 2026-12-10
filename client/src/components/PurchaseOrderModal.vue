<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen && backlogItem" class="modal-overlay" @click="close">
        <div class="modal-container" @click.stop>
          <div class="modal-header">
            <h3 class="modal-title">
              {{ mode === 'view' ? t('purchaseOrder.viewTitle') : t('purchaseOrder.createTitle') }}
            </h3>
            <button class="close-button" :aria-label="t('common.close')" @click="close">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <div class="modal-body">
            <!-- Backlog item summary -->
            <div class="item-summary">
              <div class="item-summary-main">
                <h4 class="item-name">{{ translateProductName(backlogItem.item_name) }}</h4>
                <div class="item-sku">{{ t('purchaseOrder.sku') }}: {{ backlogItem.item_sku }}</div>
              </div>
              <span class="priority-badge" :class="backlogItem.priority">
                {{ t(`priority.${backlogItem.priority}`) }}
              </span>
            </div>

            <div class="info-grid">
              <div class="info-item">
                <div class="info-label">{{ t('purchaseOrder.orderId') }}</div>
                <div class="info-value mono">{{ backlogItem.order_id }}</div>
              </div>
              <div class="info-item">
                <div class="info-label">{{ t('purchaseOrder.shortage') }}</div>
                <div class="info-value danger">{{ t('purchaseOrder.units', { count: shortage }) }}</div>
              </div>
              <div class="info-item">
                <div class="info-label">{{ t('purchaseOrder.quantityNeeded') }}</div>
                <div class="info-value">{{ t('purchaseOrder.units', { count: backlogItem.quantity_needed }) }}</div>
              </div>
              <div class="info-item">
                <div class="info-label">{{ t('purchaseOrder.quantityAvailable') }}</div>
                <div class="info-value">{{ t('purchaseOrder.units', { count: backlogItem.quantity_available }) }}</div>
              </div>
              <div class="info-item">
                <div class="info-label">{{ t('purchaseOrder.daysDelayed') }}</div>
                <div class="info-value">{{ t('purchaseOrder.days', { count: backlogItem.days_delayed }) }}</div>
              </div>
            </div>

            <hr class="divider" />

            <!-- View mode -->
            <template v-if="mode === 'view'">
              <div v-if="loadingPO" class="state-message">{{ t('purchaseOrder.loading') }}</div>
              <div v-else-if="loadError" class="form-error" role="alert">{{ loadError }}</div>
              <div v-else-if="purchaseOrder" class="info-grid">
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.poNumber') }}</div>
                  <div class="info-value mono">{{ purchaseOrder.id }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.status') }}</div>
                  <div class="info-value">
                    <span class="badge info">{{ statusLabel(purchaseOrder.status) }}</span>
                  </div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.supplierName') }}</div>
                  <div class="info-value">{{ purchaseOrder.supplier_name }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.quantity') }}</div>
                  <div class="info-value">{{ t('purchaseOrder.units', { count: purchaseOrder.quantity }) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.unitCost') }}</div>
                  <div class="info-value">{{ formatMoney(purchaseOrder.unit_cost) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.totalCost') }}</div>
                  <div class="info-value">{{ formatMoney(purchaseOrder.unit_cost * purchaseOrder.quantity) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.expectedDeliveryDate') }}</div>
                  <div class="info-value">{{ formatDate(purchaseOrder.expected_delivery_date) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.createdDate') }}</div>
                  <div class="info-value">{{ formatDate(purchaseOrder.created_date) }}</div>
                </div>
                <div v-if="purchaseOrder.notes" class="info-item full-row">
                  <div class="info-label">{{ t('purchaseOrder.notes') }}</div>
                  <div class="info-value notes">{{ purchaseOrder.notes }}</div>
                </div>
              </div>
            </template>

            <!-- Create mode -->
            <form v-else id="po-form" novalidate @submit.prevent="submit">
              <div class="form-grid">
                <div class="form-field full-row">
                  <label for="po-supplier">{{ t('purchaseOrder.supplierName') }} *</label>
                  <input id="po-supplier" v-model="form.supplier_name" type="text" maxlength="120"
                         :class="{ invalid: fieldErrors.supplier_name }" />
                  <span v-if="fieldErrors.supplier_name" class="field-error">{{ fieldErrors.supplier_name }}</span>
                </div>

                <div class="form-field">
                  <label for="po-quantity">{{ t('purchaseOrder.quantity') }} *</label>
                  <input id="po-quantity" v-model.number="form.quantity" type="number" min="1" step="1"
                         :class="{ invalid: fieldErrors.quantity }" />
                  <span v-if="fieldErrors.quantity" class="field-error">{{ fieldErrors.quantity }}</span>
                </div>

                <div class="form-field">
                  <label for="po-unit-cost">{{ t('purchaseOrder.unitCost') }} *</label>
                  <input id="po-unit-cost" v-model.number="form.unit_cost" type="number" min="0" step="0.01"
                         :class="{ invalid: fieldErrors.unit_cost }" />
                  <span v-if="fieldErrors.unit_cost" class="field-error">{{ fieldErrors.unit_cost }}</span>
                </div>

                <div class="form-field">
                  <label for="po-date">{{ t('purchaseOrder.expectedDeliveryDate') }} *</label>
                  <input id="po-date" v-model="form.expected_delivery_date" type="date"
                         :class="{ invalid: fieldErrors.expected_delivery_date }" />
                  <span v-if="fieldErrors.expected_delivery_date" class="field-error">{{ fieldErrors.expected_delivery_date }}</span>
                </div>

                <div class="form-field">
                  <label>{{ t('purchaseOrder.totalCost') }}</label>
                  <div class="total-cost">{{ totalCost === null ? '-' : formatMoney(totalCost) }}</div>
                </div>

                <div class="form-field full-row">
                  <label for="po-notes">{{ t('purchaseOrder.notes') }}</label>
                  <textarea id="po-notes" v-model="form.notes" rows="3" maxlength="500"></textarea>
                </div>
              </div>

              <div v-if="submitError" class="form-error" role="alert">{{ submitError }}</div>
            </form>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn-secondary" @click="close">{{ t('common.close') }}</button>
            <button v-if="mode !== 'view'" type="submit" form="po-form" class="btn-primary" :disabled="saving">
              {{ saving ? t('purchaseOrder.saving') : t('purchaseOrder.submit') }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

const { t, currentLocale, currentCurrency, translateProductName } = useI18n()

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  backlogItem: {
    type: Object,
    default: null
  },
  mode: {
    type: String,
    default: 'create',
    validator: (value) => ['create', 'view'].includes(value)
  }
})

const emit = defineEmits(['close', 'po-created'])

const form = reactive({
  supplier_name: '',
  quantity: 1,
  unit_cost: null,
  expected_delivery_date: '',
  notes: ''
})
const fieldErrors = reactive({})
const submitError = ref('')
const saving = ref(false)

const purchaseOrder = ref(null)
const loadingPO = ref(false)
const loadError = ref('')

const shortage = computed(() => {
  if (!props.backlogItem) return 0
  return Math.max(props.backlogItem.quantity_needed - props.backlogItem.quantity_available, 0)
})

const totalCost = computed(() => {
  const qty = Number(form.quantity)
  const cost = Number(form.unit_cost)
  if (!form.unit_cost || !qty || qty < 1 || cost <= 0) return null
  return qty * cost
})

const close = () => {
  emit('close')
}

const resetForm = () => {
  form.supplier_name = ''
  form.quantity = Math.max(shortage.value, 1)
  form.unit_cost = null
  form.expected_delivery_date = ''
  form.notes = ''
  Object.keys(fieldErrors).forEach((key) => delete fieldErrors[key])
  submitError.value = ''
  saving.value = false
}

const loadPurchaseOrder = async () => {
  purchaseOrder.value = null
  loadError.value = ''
  loadingPO.value = true
  try {
    purchaseOrder.value = await api.getPurchaseOrderByBacklogItem(props.backlogItem.id)
  } catch (err) {
    loadError.value = err.response?.status === 404
      ? t('purchaseOrder.notFound')
      : t('purchaseOrder.loadFailed')
    if (err.response?.status !== 404) console.error('Failed to load purchase order:', err)
  } finally {
    loadingPO.value = false
  }
}

// Re-initialise every time the modal opens (the parent keeps this component mounted)
watch(
  () => [props.isOpen, props.backlogItem?.id, props.mode],
  ([open]) => {
    if (!open || !props.backlogItem) return
    if (props.mode === 'view') {
      loadPurchaseOrder()
    } else {
      resetForm()
    }
  },
  { immediate: true }
)

const validate = () => {
  Object.keys(fieldErrors).forEach((key) => delete fieldErrors[key])

  if (!form.supplier_name.trim()) {
    fieldErrors.supplier_name = t('purchaseOrder.errors.supplierRequired')
  }
  // v-model.number leaves '' for an empty input, so check type as well
  if (typeof form.quantity !== 'number' || !Number.isInteger(form.quantity) || form.quantity < 1) {
    fieldErrors.quantity = t('purchaseOrder.errors.quantityInvalid')
  }
  if (typeof form.unit_cost !== 'number' || !(form.unit_cost > 0)) {
    fieldErrors.unit_cost = t('purchaseOrder.errors.unitCostInvalid')
  }
  const date = new Date(`${form.expected_delivery_date}T00:00:00`)
  if (!form.expected_delivery_date || isNaN(date.getTime())) {
    fieldErrors.expected_delivery_date = t('purchaseOrder.errors.dateRequired')
  }
  return Object.keys(fieldErrors).length === 0
}

const submit = async () => {
  if (saving.value) return
  submitError.value = ''
  if (!validate()) return

  saving.value = true
  try {
    const payload = {
      backlog_item_id: props.backlogItem.id,
      supplier_name: form.supplier_name.trim(),
      quantity: form.quantity,
      unit_cost: form.unit_cost,
      expected_delivery_date: form.expected_delivery_date
    }
    const notes = form.notes.trim()
    if (notes) payload.notes = notes

    const created = await api.createPurchaseOrder(payload)
    emit('po-created', created)
    close()
  } catch (err) {
    const status = err.response?.status
    if (status === 409) submitError.value = t('purchaseOrder.alreadyExists')
    else if (status === 404) submitError.value = t('purchaseOrder.itemNotFound')
    else submitError.value = t('purchaseOrder.createFailed')
    if (!status || status >= 500) console.error('Failed to create purchase order:', err)
  } finally {
    saving.value = false
  }
}

// Amounts from the API are USD; formatCurrencyWithDecimals converts for JPY
const formatMoney = (amount) => formatCurrencyWithDecimals(amount, currentCurrency.value, 2)

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  // Date-only strings parse as UTC; add a time so they stay on the same local day
  const date = new Date(/^\d{4}-\d{2}-\d{2}$/.test(dateString) ? `${dateString}T00:00:00` : dateString)
  if (isNaN(date.getTime())) return 'N/A'
  const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
  return date.toLocaleDateString(locale, { year: 'numeric', month: 'long', day: 'numeric' })
}

const statusLabel = (status) => {
  return status === 'pending' ? t('purchaseOrder.statusPending') : status
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 1rem;
}

.modal-container {
  background: var(--color-surface, white);
  border-radius: 12px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.15);
  max-width: 700px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.5rem;
  border-bottom: 1px solid var(--color-border);
}

.modal-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--color-ink);
  letter-spacing: -0.025em;
}

.close-button {
  background: none;
  border: none;
  color: var(--color-muted);
  cursor: pointer;
  padding: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  transition: all 0.15s ease;
}

.close-button:hover {
  background: var(--color-subtle);
  color: var(--color-ink);
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 2rem;
}

.item-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.item-summary-main {
  min-width: 0;
}

.item-name {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--color-ink);
  margin: 0 0 0.25rem 0;
}

.item-sku {
  font-size: 0.875rem;
  color: var(--color-muted);
  font-family: 'Monaco', 'Courier New', monospace;
}

.priority-badge {
  padding: 0.375rem 0.75rem;
  border-radius: 6px;
  font-size: 0.813rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
  flex-shrink: 0;
}

.priority-badge.high {
  background: #fecaca;
  color: #991b1b;
}

.priority-badge.medium {
  background: #fed7aa;
  color: #92400e;
}

.priority-badge.low {
  background: #dbeafe;
  color: #1e40af;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 1.25rem;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
}

.info-label,
.form-field label {
  font-size: 0.813rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-muted);
}

.info-value {
  font-size: 0.938rem;
  color: var(--color-ink);
  font-weight: 500;
}

.info-value.mono {
  font-family: 'Monaco', 'Courier New', monospace;
  color: var(--color-primary);
}

.info-value.danger {
  color: var(--color-danger);
}

.info-value.notes {
  white-space: pre-wrap;
  font-weight: 400;
}

.badge.info {
  display: inline-block;
  padding: 0.25rem 0.625rem;
  border-radius: 6px;
  font-size: 0.813rem;
  font-weight: 600;
  background: var(--color-info-soft);
  color: var(--color-info);
}

.full-row {
  grid-column: 1 / -1;
}

.divider {
  border: none;
  border-top: 1px solid var(--color-border);
  margin: 1.5rem 0;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.25rem;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
  min-width: 0;
}

.form-field input,
.form-field textarea {
  padding: 0.625rem 0.75rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  font-size: 0.875rem;
  font-family: inherit;
  color: var(--color-ink);
  background: var(--color-surface, white);
}

.form-field textarea {
  resize: vertical;
}

.form-field input:focus,
.form-field textarea:focus {
  outline: none;
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px var(--color-primary-soft);
}

.form-field input.invalid {
  border-color: var(--color-danger);
}

.field-error {
  font-size: 0.813rem;
  color: var(--color-danger);
}

.total-cost {
  padding: 0.625rem 0;
  font-size: 0.938rem;
  font-weight: 600;
  color: var(--color-ink);
}

.form-error {
  margin-top: 1.25rem;
  padding: 0.75rem 1rem;
  border: 1px solid #fecaca;
  border-radius: 8px;
  background: var(--color-danger-soft);
  color: var(--color-danger);
  font-size: 0.875rem;
}

.state-message {
  color: var(--color-muted);
  font-size: 0.938rem;
}

.modal-footer {
  padding: 1.5rem;
  border-top: 1px solid var(--color-border);
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

.btn-secondary {
  padding: 0.625rem 1.25rem;
  background: var(--color-subtle);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.875rem;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.15s ease;
  font-family: inherit;
}

.btn-secondary:hover {
  background: var(--color-border);
  border-color: #cbd5e1;
}

.btn-primary {
  padding: 0.625rem 1.25rem;
  background: var(--color-primary);
  border: 1px solid var(--color-primary);
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.875rem;
  color: white;
  cursor: pointer;
  transition: all 0.15s ease;
  font-family: inherit;
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-primary-hover);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 560px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
}

/* Modal transition animations */
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .modal-container,
.modal-leave-active .modal-container {
  transition: transform 0.2s ease;
}

.modal-enter-from .modal-container,
.modal-leave-to .modal-container {
  transform: scale(0.95);
}
</style>
