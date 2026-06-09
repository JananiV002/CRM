<template>
  <Dialog v-model="show" :options="{ size: '3xl' }">
    <template #body>
      <div class="bg-surface-modal px-4 pb-6 pt-5 sm:px-6">
        <div class="mb-5 flex items-center justify-between">
          <div>
            <h3 class="text-2xl font-semibold leading-6 text-ink-gray-9">
              {{ __('Create Travel Package') }}
            </h3>
          </div>
          <div class="flex items-center gap-1">
            <Button
              v-if="isManager() && !isMobileView"
              variant="ghost"
              class="w-7"
              :tooltip="__('Edit Fields Layout')"
              :icon="EditIcon"
              @click="openQuickEntryModal"
            />
            <Button
              variant="ghost"
              class="w-7"
              icon="x"
              @click="show = false"
            />
          </div>
        </div>
        <div>
          <FieldLayout
            v-if="tabs.data"
            :tabs="tabs.data"
            :data="travelPackage.doc"
            doctype="Travel Package"
          />
          <ErrorMessage v-if="error" class="mt-4" :message="__(error)" />
        </div>
      </div>
      <div class="px-4 pb-7 pt-4 sm:px-6">
        <div class="flex flex-row-reverse gap-2">
          <Button
            variant="solid"
            :label="__('Create')"
            :loading="isCreating"
            @click="createPackage"
          />
        </div>
      </div>
    </template>
  </Dialog>
</template>

<script setup>
import EditIcon from '@/components/Icons/EditIcon.vue'
import FieldLayout from '@/components/FieldLayout/FieldLayout.vue'
import { usersStore } from '@/stores/users'
import { isMobileView } from '@/composables/settings'
import { showQuickEntryModal, quickEntryProps } from '@/composables/modals'
import { createResource } from 'frappe-ui'
import { useDocument } from '@/data/document'
import { onMounted, ref, nextTick } from 'vue'
import { useRouter } from 'vue-router'

const props = defineProps({
  defaults: { type: Object, default: () => ({}) },
})

const { isManager } = usersStore()

const show = defineModel({ type: Boolean })
const router = useRouter()
const error = ref(null)
const isCreating = ref(false)

const { document: travelPackage, triggerOnBeforeCreate } = useDocument('Travel Package')

const tabs = createResource({
  url: 'crm.fcrm.doctype.crm_fields_layout.crm_fields_layout.get_fields_layout',
  cache: ['QuickEntry', 'Travel Package'],
  params: { doctype: 'Travel Package', type: 'Quick Entry' },
  auto: true,
})

const createTravelPackage = createResource({
  url: 'frappe.client.insert',
})

async function createPackage() {
  await triggerOnBeforeCreate?.()

  const { __newDocument, ...docFields } = travelPackage.doc
  createTravelPackage.submit(
    {
      doc: {
        doctype: 'Travel Package',
        ...docFields,
      },
    },
    {
      validate() {
        error.value = null
        const doc = travelPackage.doc
        if (!doc.package_name) {
          error.value = __('Package Name is mandatory')
          return error.value
        }
        if (!doc.duration_day || Number(doc.duration_day) <= 0) {
          error.value = __('Duration Day is mandatory')
          return error.value
        }
        if (!doc.duration_nights || Number(doc.duration_nights) <= 0) {
          error.value = __('Duration Nights is mandatory')
          return error.value
        }
        if (!doc.cost_per_person || Number(doc.cost_per_person) <= 0) {
          error.value = __('Cost Per Person is mandatory')
          return error.value
        }
        if (!doc.min_no_pax || Number(doc.min_no_pax) <= 0) {
          error.value = __('Min No. Pax is mandatory')
          return error.value
        }
        isCreating.value = true
      },
      onSuccess(data) {
        isCreating.value = false
        show.value = false
        travelPackage.doc = {}
        router.push({ name: 'TravelPackage', params: { packageId: data.name } })
      },
      onError(err) {
        isCreating.value = false
        error.value = err.messages ? err.messages.join('\n') : err.message
      },
    },
  )
}

function openQuickEntryModal() {
  showQuickEntryModal.value = true
  quickEntryProps.value = { doctype: 'Travel Package' }
  nextTick(() => (show.value = false))
}

onMounted(() => {
  travelPackage.doc.active = 1
  travelPackage.doc.min_no_pax = travelPackage.doc.min_no_pax || 1
  Object.assign(travelPackage.doc, props.defaults)
})
</script>
