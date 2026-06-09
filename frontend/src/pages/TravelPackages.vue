<template>
  <LayoutHeader>
    <template #left-header>
      <ViewBreadcrumbs v-model="viewControls" routeName="Travel Packages" />
    </template>
    <template #right-header>
      <CustomActions
        v-if="travelPackagesListView?.customListActions"
        :actions="travelPackagesListView.customListActions"
      />
      <Button
        variant="solid"
        :label="__('New Package')"
        iconLeft="plus"
        @click="openNewPackageModal"
      />
    </template>
  </LayoutHeader>
  <ViewControls
    ref="viewControls"
    v-model="packages"
    v-model:loadMore="loadMore"
    v-model:resizeColumn="triggerResize"
    v-model:updatedPageCount="updatedPageCount"
    doctype="Travel Package"
    :options="{ allowedViews: ['list'] }"
  />
  <TravelPackagesListView
    v-if="packages.data && rows.length"
    ref="travelPackagesListView"
    v-model="packages.data.page_length_count"
    v-model:list="packages"
    :rows="rows"
    :columns="columns"
    :options="{
      showTooltip: false,
      resizeColumn: true,
      rowCount: packages.data.row_count,
      totalCount: packages.data.total_count,
    }"
    @loadMore="() => loadMore++"
    @columnWidthUpdated="() => triggerResize++"
    @updatePageCount="(count) => (updatedPageCount = count)"
    @applyFilter="(data) => viewControls.applyFilter(data)"
    @applyLikeFilter="(data) => viewControls.applyLikeFilter(data)"
    @likeDoc="(data) => viewControls.likeDoc(data)"
    @selectionsChanged="
      (selections) => viewControls.updateSelections(selections)
    "
  />
  <EmptyState
    v-else-if="packages.data && !rows.length"
    name="Travel Packages"
    :icon="TravelPackageIcon"
  />
  <TravelPackageModal
    v-if="showPackageModal"
    v-model="showPackageModal"
  />
</template>

<script setup>
import ViewBreadcrumbs from '@/components/ViewBreadcrumbs.vue'
import CustomActions from '@/components/CustomActions.vue'
import LayoutHeader from '@/components/LayoutHeader.vue'
import ViewControls from '@/components/ViewControls.vue'
import TravelPackagesListView from '@/components/ListViews/TravelPackagesListView.vue'
import TravelPackageModal from '@/components/Modals/TravelPackageModal.vue'
import TravelPackageIcon from '@/components/Icons/TravelPackageIcon.vue'
import EmptyState from '@/components/ListViews/EmptyState.vue'
import { getMeta } from '@/stores/meta'
import { formatDate, timeAgo } from '@/utils'
import { ref, computed } from 'vue'

const { getFormattedFloat, getFormattedCurrency } = getMeta('Travel Package')

const showPackageModal = ref(false)

const travelPackagesListView = ref(null)
const packages = ref({})
const loadMore = ref(1)
const triggerResize = ref(1)
const updatedPageCount = ref(20)
const viewControls = ref(null)

function openNewPackageModal() {
  showPackageModal.value = true
}

const rows = computed(() => {
  const vt = packages.value?.data?.view_type
  if (
    !packages.value?.data?.data ||
    (vt != null && !['list', 'group_by'].includes(vt))
  )
    return []
  return packages.value.data.data.map((pkg) => {
    let _rows = {}
    packages.value.data.rows.forEach((row) => {
      _rows[row] = pkg[row]

      let fieldType = packages.value.data.columns?.find(
        (col) => (col.key || col.value) == row,
      )?.type

      if (
        fieldType &&
        ['Date', 'Datetime'].includes(fieldType) &&
        !['modified', 'creation'].includes(row)
      ) {
        _rows[row] = formatDate(pkg[row], '', true, fieldType == 'Datetime')
      }

      if (fieldType && fieldType == 'Currency') {
        _rows[row] = getFormattedCurrency(row, pkg)
      }

      if (fieldType && fieldType == 'Float') {
        _rows[row] = getFormattedFloat(row, pkg)
      }

      if (['modified', 'creation'].includes(row)) {
        _rows[row] = {
          label: formatDate(pkg[row]),
          timeAgo: __(timeAgo(pkg[row])),
        }
      }
    })
    return _rows
  })
})

const columns = computed(() => {
  let _columns = packages.value?.data?.columns || []
  if (_columns.length) {
    _columns = _columns.map((col, index) => {
      if (index === _columns.length - 1) {
        return { ...col, align: 'right' }
      }
      return col
    })
  }
  return _columns
})
</script>
