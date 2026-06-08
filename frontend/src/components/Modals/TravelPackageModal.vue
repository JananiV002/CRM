<template>
  <Dialog
    v-model="open"
    :options="{
      size: '5xl',
      title: isNew ? __('New Travel Package') : __('Travel Package'),
    }"
  >
    <template #body-content>
      <!-- Loading state -->
      <div v-if="loading" class="flex items-center justify-center py-12">
        <div class="flex flex-col items-center gap-3">
          <div class="animate-spin rounded-full h-8 w-8 border-2 border-surface-gray-5 border-t-blue-600" />
          <span class="text-sm text-ink-gray-5">{{ __('Loading...') }}</span>
        </div>
      </div>

      <!-- Form -->
      <div v-else class="space-y-6">
        <!-- Header Info -->
        <div v-if="!isNew" class="flex items-center justify-between px-1 py-2 bg-surface-gray-1 rounded-lg">
          <div class="flex items-center gap-4">
            <span class="text-xs text-ink-gray-5">{{ __('ID') }}: <span class="font-mono text-ink-gray-8">{{ packageDoc.name }}</span></span>
            <span
              :class="getStatusClass(packageDoc.docstatus)"
              class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium"
            >
              {{ getStatusLabel(packageDoc.docstatus) }}
            </span>
            <span
              :class="packageDoc.active ? 'bg-green-50 text-green-700' : 'bg-surface-gray-2 text-ink-gray-5'"
              class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium"
            >
              <span :class="packageDoc.active ? 'bg-green-500' : 'bg-ink-gray-3'" class="h-1.5 w-1.5 rounded-full" />
              {{ packageDoc.active ? __('Active') : __('Inactive') }}
            </span>
          </div>
          <Button
            variant="ghost"
            size="sm"
            :label="__('Open in ERP')"
            @click="openInERP"
          >
            <template #suffix>
              <FeatherIcon name="external-link" class="h-3.5 w-3.5" />
            </template>
          </Button>
        </div>

        <!-- Section: Basic Details -->
        <div>
          <h3 class="text-sm font-semibold text-ink-gray-8 mb-3 flex items-center gap-2">
            <FeatherIcon name="info" class="h-4 w-4 text-blue-600" />
            {{ __('Basic Details') }}
          </h3>
          <div class="grid grid-cols-2 gap-4">
            <div class="space-y-1">
              <label class="text-xs font-medium text-ink-gray-6">{{ __('Package Name') }} <span class="text-red-500">*</span></label>
              <input
                v-model="packageDoc.package_name"
                type="text"
                :placeholder="__('Enter package name')"
                :readonly="isReadOnly"
                class="w-full px-3 py-2 text-sm border border-outline-gray-modals rounded-lg bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 disabled:bg-surface-gray-1 transition-all"
              />
            </div>

            <div class="space-y-1">
              <label class="text-xs font-medium text-ink-gray-6">{{ __('Package Type') }}</label>
              <input
                v-model="packageDoc.package_type"
                type="text"
                :placeholder="__('e.g. Honeymoon, Family, Adventure')"
                :readonly="isReadOnly"
                class="w-full px-3 py-2 text-sm border border-outline-gray-modals rounded-lg bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 disabled:bg-surface-gray-1 transition-all"
              />
            </div>

            <div class="space-y-1">
              <label class="text-xs font-medium text-ink-gray-6">{{ __('Min Passengers (Pax)') }}</label>
              <input
                v-model="packageDoc.min_no_pax"
                type="number"
                min="1"
                :placeholder="__('Minimum passengers')"
                :readonly="isReadOnly"
                class="w-full px-3 py-2 text-sm border border-outline-gray-modals rounded-lg bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 disabled:bg-surface-gray-1 transition-all"
              />
            </div>

            <div class="space-y-1">
              <label class="text-xs font-medium text-ink-gray-6">{{ __('Hotel Rating (Stars)') }}</label>
              <div class="flex items-center gap-2">
                <input
                  v-model="packageDoc.hotel_rating"
                  type="number"
                  min="1"
                  max="5"
                  :placeholder="__('1-5 stars')"
                  :readonly="isReadOnly"
                  class="w-full px-3 py-2 text-sm border border-outline-gray-modals rounded-lg bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 disabled:bg-surface-gray-1 transition-all"
                />
                <div class="flex gap-0.5">
                  <span
                    v-for="i in 5"
                    :key="i"
                    :class="i <= (packageDoc.hotel_rating || 0) ? 'text-amber-400' : 'text-ink-gray-3'"
                    class="text-lg"
                  >★</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Section: Duration & Pricing -->
        <div>
          <h3 class="text-sm font-semibold text-ink-gray-8 mb-3 flex items-center gap-2">
            <FeatherIcon name="clock" class="h-4 w-4 text-blue-600" />
            {{ __('Duration & Pricing') }}
          </h3>
          <div class="grid grid-cols-3 gap-4">
            <div class="space-y-1">
              <label class="text-xs font-medium text-ink-gray-6">{{ __('Duration (Days)') }}</label>
              <input
                v-model="packageDoc.duration_day"
                type="number"
                min="0"
                :readonly="isReadOnly"
                class="w-full px-3 py-2 text-sm border border-outline-gray-modals rounded-lg bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 disabled:bg-surface-gray-1 transition-all"
              />
            </div>
            <div class="space-y-1">
              <label class="text-xs font-medium text-ink-gray-6">{{ __('Duration (Nights)') }}</label>
              <input
                v-model="packageDoc.duration_nights"
                type="number"
                min="0"
                :readonly="isReadOnly"
                class="w-full px-3 py-2 text-sm border border-outline-gray-modals rounded-lg bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 disabled:bg-surface-gray-1 transition-all"
              />
            </div>
            <div class="space-y-1">
              <label class="text-xs font-medium text-ink-gray-6">{{ __('Cost Per Person (₹)') }}</label>
              <input
                v-model="packageDoc.cost_per_person"
                type="number"
                min="0"
                :readonly="isReadOnly"
                class="w-full px-3 py-2 text-sm border border-outline-gray-modals rounded-lg bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 disabled:bg-surface-gray-1 transition-all"
              />
            </div>
          </div>
        </div>

        <!-- Section: Description -->
        <div>
          <h3 class="text-sm font-semibold text-ink-gray-8 mb-3 flex items-center gap-2">
            <FeatherIcon name="file-text" class="h-4 w-4 text-blue-600" />
            {{ __('Description') }}
          </h3>
          <textarea
            v-model="packageDoc.description"
            :placeholder="__('Enter package description, itinerary highlights, inclusions/exclusions...')"
            :readonly="isReadOnly"
            rows="4"
            class="w-full px-3 py-2 text-sm border border-outline-gray-modals rounded-lg bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 disabled:bg-surface-gray-1 transition-all resize-none"
          />
        </div>

        <!-- Active toggle for new/edit -->
        <div v-if="!isReadOnly" class="flex items-center gap-3 p-3 bg-surface-gray-1 rounded-lg">
          <div class="flex-1">
            <p class="text-sm font-medium text-ink-gray-8">{{ __('Active') }}</p>
            <p class="text-xs text-ink-gray-5">{{ __('Enable to make this package available for booking') }}</p>
          </div>
          <button
            class="relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none"
            :class="packageDoc.active ? 'bg-blue-600' : 'bg-surface-gray-4'"
            @click="packageDoc.active = packageDoc.active ? 0 : 1"
          >
            <span
              class="inline-block h-4 w-4 transform rounded-full bg-white shadow-sm transition-transform"
              :class="packageDoc.active ? 'translate-x-6' : 'translate-x-1'"
            />
          </button>
        </div>

        <!-- Read-only Additional Info -->
        <div v-if="!isNew && (packageDoc.owner || packageDoc.creation)" class="border-t border-outline-gray-modals pt-4">
          <div class="grid grid-cols-2 gap-4 text-xs text-ink-gray-5">
            <div v-if="packageDoc.owner">
              <span class="font-medium">{{ __('Created By') }}:</span> {{ packageDoc.owner }}
            </div>
            <div v-if="packageDoc.creation">
              <span class="font-medium">{{ __('Created On') }}:</span>
              {{ new Date(packageDoc.creation).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) }}
            </div>
          </div>
        </div>
      </div>
    </template>

    <template #actions>
      <div class="flex items-center justify-between w-full">
        <div class="flex gap-2">
          <Button
            v-if="!isNew && !isReadOnly"
            variant="ghost"
            theme="red"
            :label="__('Delete')"
            :loading="deleting"
            @click="deletePackage"
          />
        </div>
        <div class="flex gap-2">
          <Button
            variant="ghost"
            :label="__('Cancel')"
            @click="open = false"
          />
          <Button
            v-if="!isReadOnly"
            variant="solid"
            :label="isNew ? __('Create') : __('Save')"
            :loading="saving"
            @click="savePackage"
          />
          <Button
            v-if="isReadOnly"
            variant="subtle"
            :label="__('Edit')"
            @click="isReadOnly = false"
          >
            <template #prefix>
              <FeatherIcon name="edit-2" class="h-3.5 w-3.5" />
            </template>
          </Button>
        </div>
      </div>
    </template>
  </Dialog>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import { Dialog, Button, FeatherIcon, call, toast } from 'frappe-ui'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  packageName: { type: String, default: null },
  isNew: { type: Boolean, default: false },
})

const emit = defineEmits(['update:modelValue', 'saved', 'deleted'])

const open = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val),
})

const loading = ref(false)
const saving = ref(false)
const deleting = ref(false)
const isReadOnly = ref(!props.isNew)
const packageDoc = ref({
  package_name: '',
  package_type: '',
  min_no_pax: 1,
  hotel_rating: '',
  duration_day: 0,
  duration_nights: 0,
  cost_per_person: 0,
  description: '',
  active: 1,
})

watch(() => props.modelValue, async (val) => {
  if (val) {
    isReadOnly.value = !props.isNew
    if (props.packageName && !props.isNew) {
      await fetchPackage(props.packageName)
    } else {
      packageDoc.value = {
        package_name: '',
        package_type: '',
        min_no_pax: 1,
        hotel_rating: '',
        duration_day: 0,
        duration_nights: 0,
        cost_per_person: 0,
        description: '',
        active: 1,
      }
    }
  }
})

async function fetchPackage(name) {
  loading.value = true
  try {
    const doc = await call('crm.api.travel_package.get_travel_package', { name })
    packageDoc.value = doc || {}
  } catch (e) {
    toast.error(e.message || __('Failed to load package'))
  } finally {
    loading.value = false
  }
}

async function savePackage() {
  if (!packageDoc.value.package_name) {
    toast.error(__('Package Name is required'))
    return
  }

  saving.value = true
  try {
    if (props.isNew) {
      await call('crm.api.travel_package.create_travel_package', {
        doc: packageDoc.value,
      })
      toast.success(__('Travel Package created successfully'))
    } else {
      await call('crm.api.travel_package.update_travel_package', {
        name: props.packageName,
        doc: packageDoc.value,
      })
      toast.success(__('Travel Package updated successfully'))
    }
    emit('saved')
  } catch (e) {
    toast.error(e.message || __('Failed to save package'))
  } finally {
    saving.value = false
  }
}

async function deletePackage() {
  if (!confirm(__('Are you sure you want to delete this Travel Package?'))) return

  deleting.value = true
  try {
    await call('crm.api.travel_package.delete_travel_package', {
      name: props.packageName,
    })
    toast.success(__('Travel Package deleted successfully'))
    emit('deleted')
  } catch (e) {
    toast.error(e.message || __('Failed to delete package'))
  } finally {
    deleting.value = false
  }
}

function openInERP() {
  window.open(`/desk#Form/Travel Package/${props.packageName}`, '_blank')
}

function getStatusClass(docstatus) {
  if (docstatus === 1) return 'bg-blue-50 text-blue-700'
  if (docstatus === 2) return 'bg-red-50 text-red-700'
  return 'bg-surface-gray-2 text-ink-gray-5'
}

function getStatusLabel(docstatus) {
  if (docstatus === 1) return __('Submitted')
  if (docstatus === 2) return __('Cancelled')
  return __('Draft')
}
</script>
