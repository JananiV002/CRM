<template>
  <LayoutHeader>
    <template #left-header>
      <div class="flex items-center gap-2">
        <TravelPackageIcon class="h-4 w-4 text-ink-gray-7" />
        <span class="text-base font-medium text-ink-gray-9">{{ __('Travel Packages') }}</span>
      </div>
    </template>
    <template #right-header>
      <div class="flex items-center gap-2">
        <Button
          variant="ghost"
          :label="__('Refresh')"
          @click="refreshPackages"
        >
          <template #prefix>
            <RefreshIcon class="h-4 w-4" />
          </template>
        </Button>
        <Button
          variant="solid"
          :label="__('New Package')"
          @click="openNewPackageModal"
        >
          <template #prefix>
            <FeatherIcon name="plus" class="h-4 w-4" />
          </template>
        </Button>
      </div>
    </template>
  </LayoutHeader>

  <!-- Filters Bar -->
  <div class="flex items-center gap-3 px-5 py-3 border-b border-outline-gray-modals bg-surface-white">
    <div class="flex-1 relative">
      <FeatherIcon
        name="search"
        class="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-ink-gray-4"
      />
      <input
        v-model="searchQuery"
        type="text"
        :placeholder="__('Search packages...')"
        class="w-full pl-9 pr-4 py-1.5 text-sm border border-outline-gray-modals rounded-lg bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 transition-all"
        @input="debouncedSearch"
      />
    </div>

    <select
      v-model="selectedType"
      class="text-sm border border-outline-gray-modals rounded-lg px-3 py-1.5 bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 cursor-pointer"
      @change="applyFilters"
    >
      <option value="">{{ __('All Types') }}</option>
      <option v-for="type in packageTypes" :key="type" :value="type">{{ type }}</option>
    </select>

    <select
      v-model="selectedStatus"
      class="text-sm border border-outline-gray-modals rounded-lg px-3 py-1.5 bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 cursor-pointer"
      @change="applyFilters"
    >
      <option value="">{{ __('All Status') }}</option>
      <option value="0">{{ __('Draft') }}</option>
      <option value="1">{{ __('Submitted') }}</option>
    </select>

    <select
      v-model="activeFilter"
      class="text-sm border border-outline-gray-modals rounded-lg px-3 py-1.5 bg-surface-white text-ink-gray-8 focus:outline-none focus:ring-2 focus:ring-outline-gray-3 cursor-pointer"
      @change="applyFilters"
    >
      <option value="">{{ __('Active/Inactive') }}</option>
      <option value="1">{{ __('Active Only') }}</option>
      <option value="0">{{ __('Inactive Only') }}</option>
    </select>

    <Button
      v-if="hasFilters"
      variant="ghost"
      size="sm"
      :label="__('Clear')"
      @click="clearFilters"
    />
  </div>

  <!-- Loading State -->
  <div
    v-if="loading"
    class="flex items-center justify-center h-64"
  >
    <div class="flex flex-col items-center gap-3">
      <div class="animate-spin rounded-full h-8 w-8 border-2 border-surface-gray-5 border-t-blue-600"></div>
      <span class="text-sm text-ink-gray-5">{{ __('Loading packages...') }}</span>
    </div>
  </div>

  <!-- Error State -->
  <div
    v-else-if="error"
    class="flex flex-col items-center justify-center h-64 gap-4"
  >
    <FeatherIcon name="alert-circle" class="h-12 w-12 text-ink-red-3" />
    <p class="text-ink-gray-6 text-sm">{{ error }}</p>
    <Button variant="subtle" :label="__('Try Again')" @click="loadPackages" />
  </div>

  <!-- Empty State -->
  <div
    v-else-if="!loading && packages.length === 0"
    class="flex flex-col items-center justify-center h-64 gap-4"
  >
    <div class="rounded-full bg-surface-gray-2 p-6">
      <TravelPackageIcon class="h-10 w-10 text-ink-gray-4" />
    </div>
    <div class="text-center">
      <p class="text-base font-medium text-ink-gray-7">{{ __('No Travel Packages') }}</p>
      <p class="text-sm text-ink-gray-5 mt-1">
        {{ hasFilters ? __('No packages match your filters') : __('Create your first travel package to get started') }}
      </p>
    </div>
    <Button
      v-if="!hasFilters"
      variant="solid"
      :label="__('New Package')"
      @click="openNewPackageModal"
    >
      <template #prefix>
        <FeatherIcon name="plus" class="h-4 w-4" />
      </template>
    </Button>
    <Button
      v-else
      variant="ghost"
      :label="__('Clear Filters')"
      @click="clearFilters"
    />
  </div>

  <!-- Packages Table -->
  <div v-else class="flex-1 overflow-auto">
    <table class="w-full border-collapse">
      <thead class="sticky top-0 z-10 bg-surface-white border-b border-outline-gray-modals">
        <tr>
          <th
            v-for="col in columns"
            :key="col.key"
            class="px-4 py-3 text-left text-xs font-semibold text-ink-gray-5 uppercase tracking-wider cursor-pointer select-none hover:bg-surface-gray-1 transition-colors"
            @click="sortBy(col.key)"
          >
            <div class="flex items-center gap-1.5">
              {{ __(col.label) }}
              <span v-if="sortField === col.key" class="text-ink-gray-7">
                {{ sortOrder === 'asc' ? '↑' : '↓' }}
              </span>
            </div>
          </th>
          <th class="px-4 py-3 text-right text-xs font-semibold text-ink-gray-5 uppercase tracking-wider">
            {{ __('Actions') }}
          </th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="pkg in packages"
          :key="pkg.name"
          class="border-b border-outline-gray-modals hover:bg-surface-gray-1 cursor-pointer transition-colors group"
          @click="openPackage(pkg)"
        >
          <td class="px-4 py-3">
            <div class="flex items-center gap-2">
              <div class="rounded-lg bg-blue-50 p-1.5">
                <TravelPackageIcon class="h-4 w-4 text-blue-600" />
              </div>
              <div>
                <p class="text-sm font-medium text-ink-gray-9">{{ pkg.package_name || pkg.name }}</p>
                <p class="text-xs text-ink-gray-5">{{ pkg.name }}</p>
              </div>
            </div>
          </td>
          <td class="px-4 py-3">
            <span
              v-if="pkg.package_type"
              class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-purple-50 text-purple-700"
            >
              {{ pkg.package_type }}
            </span>
            <span v-else class="text-ink-gray-4 text-sm">—</span>
          </td>
          <td class="px-4 py-3 text-sm text-ink-gray-7">
            <div class="flex items-center gap-1">
              <FeatherIcon name="users" class="h-3.5 w-3.5 text-ink-gray-4" />
              {{ pkg.min_no_pax || '—' }}
            </div>
          </td>
          <td class="px-4 py-3 text-sm text-ink-gray-7">
            <div v-if="pkg.duration_day || pkg.duration_nights" class="flex items-center gap-1">
              <FeatherIcon name="clock" class="h-3.5 w-3.5 text-ink-gray-4" />
              {{ pkg.duration_day || 0 }}D / {{ pkg.duration_nights || 0 }}N
            </div>
            <span v-else class="text-ink-gray-4">—</span>
          </td>
          <td class="px-4 py-3 text-sm text-ink-gray-7">
            <div v-if="pkg.hotel_rating" class="flex items-center gap-1">
              <span class="text-amber-500">★</span>
              {{ pkg.hotel_rating }}
            </div>
            <span v-else class="text-ink-gray-4">—</span>
          </td>
          <td class="px-4 py-3 text-sm font-medium text-ink-gray-9">
            <span v-if="pkg.cost_per_person">
              ₹{{ Number(pkg.cost_per_person).toLocaleString('en-IN') }}
            </span>
            <span v-else class="text-ink-gray-4">—</span>
          </td>
          <td class="px-4 py-3">
            <div class="flex items-center gap-2">
              <span
                :class="pkg.active ? 'bg-green-50 text-green-700' : 'bg-surface-gray-2 text-ink-gray-5'"
                class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium"
              >
                <span
                  :class="pkg.active ? 'bg-green-500' : 'bg-ink-gray-3'"
                  class="h-1.5 w-1.5 rounded-full"
                />
                {{ pkg.active ? __('Active') : __('Inactive') }}
              </span>
              <span
                :class="getStatusClass(pkg.docstatus)"
                class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium"
              >
                {{ getStatusLabel(pkg.docstatus) }}
              </span>
            </div>
          </td>
          <td class="px-4 py-3 text-sm text-ink-gray-5 text-right">
            {{ formatDate(pkg.modified) }}
          </td>
          <td class="px-4 py-3 text-right" @click.stop>
            <Dropdown
              :options="getPackageActions(pkg)"
              variant="ghost"
            >
              <Button
                icon="more-horizontal"
                variant="ghost"
                class="opacity-0 group-hover:opacity-100 transition-opacity"
              />
            </Dropdown>
          </td>
        </tr>
      </tbody>
    </table>

    <!-- Pagination -->
    <div class="flex items-center justify-between px-5 py-3 border-t border-outline-gray-modals bg-surface-white">
      <div class="flex items-center gap-2 text-sm text-ink-gray-5">
        <span>{{ __('Showing') }}</span>
        <select
          v-model="pageLength"
          class="border border-outline-gray-modals rounded px-2 py-1 text-sm bg-surface-white text-ink-gray-8 focus:outline-none"
          @change="loadPackages"
        >
          <option :value="20">20</option>
          <option :value="50">50</option>
          <option :value="100">100</option>
        </select>
        <span>{{ __('of {0} packages', [totalCount]) }}</span>
      </div>
      <div class="flex items-center gap-2">
        <Button
          variant="ghost"
          size="sm"
          :disabled="currentPage === 1"
          @click="prevPage"
        >
          <template #prefix>
            <FeatherIcon name="chevron-left" class="h-4 w-4" />
          </template>
          {{ __('Previous') }}
        </Button>
        <span class="text-sm text-ink-gray-5 px-2">
          {{ __('Page {0} of {1}', [currentPage, totalPages]) }}
        </span>
        <Button
          variant="ghost"
          size="sm"
          :disabled="currentPage >= totalPages"
          @click="nextPage"
        >
          {{ __('Next') }}
          <template #suffix>
            <FeatherIcon name="chevron-right" class="h-4 w-4" />
          </template>
        </Button>
      </div>
    </div>
  </div>

  <!-- Package Detail Modal -->
  <TravelPackageModal
    v-if="showPackageModal"
    v-model="showPackageModal"
    :package-name="selectedPackageName"
    :is-new="isNewPackage"
    @saved="onPackageSaved"
    @deleted="onPackageDeleted"
  />
</template>

<script setup>
import LayoutHeader from '@/components/LayoutHeader.vue'
import TravelPackageIcon from '@/components/Icons/TravelPackageIcon.vue'
import TravelPackageModal from '@/components/Modals/TravelPackageModal.vue'
import RefreshIcon from '@/components/Icons/RefreshIcon.vue'
import { FeatherIcon, Dropdown, Button } from 'frappe-ui'
import { call } from 'frappe-ui'
import { ref, computed, onMounted, watch } from 'vue'

const loading = ref(false)
const error = ref(null)
const packages = ref([])
const totalCount = ref(0)
const currentPage = ref(1)
const pageLength = ref(20)
const searchQuery = ref('')
const selectedType = ref('')
const selectedStatus = ref('')
const activeFilter = ref('')
const sortField = ref('modified')
const sortOrder = ref('desc')
const packageTypes = ref([])
const showPackageModal = ref(false)
const selectedPackageName = ref(null)
const isNewPackage = ref(false)

let searchTimer = null

const columns = [
  { key: 'package_name', label: 'Package Name' },
  { key: 'package_type', label: 'Type' },
  { key: 'min_no_pax', label: 'Min Pax' },
  { key: 'duration', label: 'Duration' },
  { key: 'hotel_rating', label: 'Hotel Rating' },
  { key: 'cost_per_person', label: 'Cost/Person' },
  { key: 'active', label: 'Status' },
  { key: 'modified', label: 'Last Modified' },
]

const hasFilters = computed(() => {
  return searchQuery.value || selectedType.value || selectedStatus.value !== '' || activeFilter.value !== ''
})

const totalPages = computed(() => {
  return Math.max(1, Math.ceil(totalCount.value / pageLength.value))
})

async function loadPackages() {
  loading.value = true
  error.value = null

  try {
    const filters = {}
    if (selectedStatus.value !== '') {
      filters.docstatus = parseInt(selectedStatus.value)
    }
    if (selectedType.value) {
      filters.package_type = selectedType.value
    }
    if (activeFilter.value !== '') {
      filters.active = parseInt(activeFilter.value)
    }

    const result = await call('crm.api.travel_package.get_travel_packages', {
      page_length: pageLength.value,
      start: (currentPage.value - 1) * pageLength.value,
      filters,
      order_by: `${sortField.value} ${sortOrder.value}`,
      search: searchQuery.value || null,
    })

    packages.value = result?.data || []
    totalCount.value = result?.total_count || 0
    error.value = result?.error || null
  } catch (e) {
    error.value = e.message || __('Failed to load travel packages')
    packages.value = []
  } finally {
    loading.value = false
  }
}

async function loadPackageTypes() {
  try {
    const types = await call('crm.api.travel_package.get_package_types')
    packageTypes.value = types || []
  } catch (e) {
    packageTypes.value = []
  }
}

function debouncedSearch() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    currentPage.value = 1
    loadPackages()
  }, 400)
}

function applyFilters() {
  currentPage.value = 1
  loadPackages()
}

function clearFilters() {
  searchQuery.value = ''
  selectedType.value = ''
  selectedStatus.value = ''
  activeFilter.value = ''
  currentPage.value = 1
  loadPackages()
}

function sortBy(field) {
  if (sortField.value === field) {
    sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortField.value = field
    sortOrder.value = 'asc'
  }
  loadPackages()
}

function prevPage() {
  if (currentPage.value > 1) {
    currentPage.value--
    loadPackages()
  }
}

function nextPage() {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
    loadPackages()
  }
}

function refreshPackages() {
  loadPackages()
}

function openPackage(pkg) {
  selectedPackageName.value = pkg.name
  isNewPackage.value = false
  showPackageModal.value = true
}

function openNewPackageModal() {
  selectedPackageName.value = null
  isNewPackage.value = true
  showPackageModal.value = true
}

function getPackageActions(pkg) {
  return [
    {
      label: __('View / Edit'),
      icon: 'edit',
      onClick: () => openPackage(pkg),
    },
    {
      label: __('Open in ERP'),
      icon: 'external-link',
      onClick: () => window.open(`/desk#Form/Travel Package/${pkg.name}`, '_blank'),
    },
  ]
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

function formatDate(dateStr) {
  if (!dateStr) return '—'
  const date = new Date(dateStr)
  const now = new Date()
  const diff = Math.floor((now - date) / 1000)

  if (diff < 60) return __('just now')
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`

  return date.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })
}

function onPackageSaved() {
  loadPackages()
  showPackageModal.value = false
}

function onPackageDeleted() {
  loadPackages()
  showPackageModal.value = false
}

onMounted(async () => {
  await Promise.all([loadPackages(), loadPackageTypes()])
})
</script>
