<template>
  <LayoutHeader v-if="doc.name || errorTitle">
    <template #left-header>
      <Breadcrumbs :items="breadcrumbs">
        <template #prefix="{ item }">
          <TravelPackageIcon
            v-if="item.icon === 'travel-package'"
            class="mr-2 h-4 w-4 text-ink-gray-5"
          />
        </template>
      </Breadcrumbs>
    </template>
    <template v-if="!errorTitle" #right-header>
      <CustomActions
        v-if="travelPackage._actions?.length"
        :actions="travelPackage._actions"
      />
    </template>
  </LayoutHeader>
  <div v-if="doc.name" class="flex h-full overflow-hidden">
    <Tabs
      v-model="tabIndex"
      as="div"
      :tabs="tabs"
      class="flex flex-1 overflow-hidden flex-col [&_[role='tab']]:px-0 [&_[role='tab']]:shrink-0 [&_[role='tablist']]:px-5 [&_[role='tablist']::-webkit-scrollbar]:h-0 [&_[role='tablist']]:min-h-[45px] [&_[role='tablist']]:gap-7.5 [&_[role='tabpanel']:not([hidden])]:flex [&_[role='tabpanel']:not([hidden])]:grow"
    >
      <template #tab-panel>
        <Activities
          ref="activities"
          v-model:reload="reload"
          v-model:tabIndex="tabIndex"
          doctype="Travel Package"
          :docname="packageId"
          :tabs="tabs"
        />
      </template>
    </Tabs>
    <Resizer side="right" class="flex flex-col justify-between border-l">
      <div class="border-b p-5">
        <div class="flex items-center gap-3">
          <div
            class="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-surface-gray-2"
          >
            <TravelPackageIcon class="h-7 w-7 text-ink-gray-6" />
          </div>
          <div class="flex flex-col gap-1 min-w-0">
            <div class="truncate text-xl font-semibold text-ink-gray-9">
              {{ doc.package_name || packageId }}
            </div>
            <div v-if="doc.package_type" class="truncate text-sm text-ink-gray-5">
              {{ doc.package_type }}
            </div>
          </div>
        </div>
        <div class="mt-4 flex gap-1.5">
          <Button
            v-if="canDelete"
            :label="__('Delete')"
            theme="red"
            size="sm"
            iconLeft="trash-2"
            @click="deletePackage"
          />
          <Button
            :tooltip="__('Open in ERP')"
            icon="external-link"
            size="sm"
            @click="openInERP"
          />
        </div>
      </div>
      <div
        v-if="sections.data?.length"
        class="flex flex-1 flex-col justify-between overflow-hidden"
      >
        <SidePanelLayout
          :sections="sections.data"
          doctype="Travel Package"
          :docname="packageId"
          @reload="sections.reload"
        />
      </div>
    </Resizer>
  </div>
  <ErrorPage
    v-else-if="errorTitle"
    :errorTitle="errorTitle"
    :errorMessage="errorMessage"
  />
</template>

<script setup>
import ErrorPage from '@/components/ErrorPage.vue'
import Resizer from '@/components/Resizer.vue'
import SidePanelLayout from '@/components/SidePanelLayout.vue'
import LayoutHeader from '@/components/LayoutHeader.vue'
import CustomActions from '@/components/CustomActions.vue'
import TravelPackageIcon from '@/components/Icons/TravelPackageIcon.vue'
import Activities from '@/components/Activities/Activities.vue'
import ActivityIcon from '@/components/Icons/ActivityIcon.vue'
import CommentIcon from '@/components/Icons/CommentIcon.vue'
import DetailsIcon from '@/components/Icons/DetailsIcon.vue'
import EventIcon from '@/components/Icons/EventIcon.vue'
import TaskIcon from '@/components/Icons/TaskIcon.vue'
import NoteIcon from '@/components/Icons/NoteIcon.vue'
import AttachmentIcon from '@/components/Icons/AttachmentIcon.vue'
import { useDocument } from '@/data/document'
import { getMeta } from '@/stores/meta'
import { getView } from '@/utils/view'
import { Breadcrumbs, Tabs, createResource, toast, call } from 'frappe-ui'
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useActiveTabManager } from '@/composables/useActiveTabManager'

const props = defineProps({
  packageId: { type: String, required: true },
})

const route = useRoute()
const router = useRouter()

const errorTitle = ref('')
const errorMessage = ref('')

const {
  document: travelPackage,
  permissions,
  error,
} = useDocument('Travel Package', props.packageId)

watch(error, (err) => {
  if (err) {
    errorTitle.value = __(
      err.exc_type === 'DoesNotExistError' ? 'Document Not Found' : 'Error Occurred',
    )
    errorMessage.value = __(err.messages?.[0] || 'An Error Occurred')
  } else {
    errorTitle.value = ''
    errorMessage.value = ''
  }
})

const canDelete = computed(() => permissions.data?.permissions?.delete || false)
const doc = computed(() => travelPackage.doc || {})

const { doctypeMeta } = getMeta('Travel Package')

const title = computed(() => {
  let t = doctypeMeta.value?.title_field || 'name'
  return travelPackage.doc?.[t] || props.packageId
})

const breadcrumbs = computed(() => {
  let items = [{ label: __('Travel Packages'), route: { name: 'Travel Packages' } }]

  if (route.query.view || route.query.viewType) {
    let view = getView(route.query.view, route.query.viewType, 'Travel Package')
    if (view) {
      items.push({
        label: __(view.label),
        icon: 'travel-package',
        route: {
          name: 'Travel Packages',
          params: { viewType: route.query.viewType },
          query: { view: route.query.view },
        },
      })
    }
  }

  items.push({
    label: title.value,
    route: { name: 'TravelPackage', params: { packageId: props.packageId } },
  })
  return items
})

const sections = createResource({
  url: 'crm.fcrm.doctype.crm_fields_layout.crm_fields_layout.get_sidepanel_sections',
  cache: ['sidePanelSections', 'Travel Package'],
  params: { doctype: 'Travel Package' },
  auto: true,
})

const tabs = computed(() => [
  { name: 'Activity', label: __('Activity'), icon: ActivityIcon },
  { name: 'Comments', label: __('Comments'), icon: CommentIcon },
  { name: 'Data', label: __('Data'), icon: DetailsIcon },
  { name: 'Events', label: __('Events'), icon: EventIcon },
  { name: 'Tasks', label: __('Tasks'), icon: TaskIcon },
  { name: 'Notes', label: __('Notes'), icon: NoteIcon },
  { name: 'Attachments', label: __('Attachments'), icon: AttachmentIcon },
])

const { tabIndex } = useActiveTabManager(tabs, 'lastTravelPackageTab')

const reload = ref(false)
const activities = ref(null)

async function deletePackage() {
  if (!confirm(__('Are you sure you want to delete this Travel Package?'))) return
  try {
    await call('frappe.client.delete', {
      doctype: 'Travel Package',
      name: props.packageId,
    })
    toast.success(__('Travel Package deleted'))
    router.push({ name: 'Travel Packages' })
  } catch (e) {
    toast.error(e.messages?.[0] || __('Failed to delete'))
  }
}

function openInERP() {
  window.open(`/desk#Form/Travel Package/${props.packageId}`, '_blank')
}
</script>
