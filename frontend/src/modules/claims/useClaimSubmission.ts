import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';
import { createClaimRequest } from '@/api/claims';
import { normalizeApiError, todayIsoDate } from '@/shared/utils/display';

export function useClaimSubmission() {
  const router = useRouter();
  const submitting = ref(false);
  const error = ref('');
  const fieldErrors = ref<Record<string, string[]>>({});

  const form = reactive({
    pet: '',
    date_of_event: todayIsoDate(),
    invoice_date: todayIsoDate(),
    amount: '',
  });

  const invoiceFile = ref<File | null>(null);

  function setInvoiceFile(file: File | null) {
    invoiceFile.value = file;
  }

  function fieldError(name: string) {
    return fieldErrors.value[name]?.[0] ?? '';
  }

  async function submit() {
    if (submitting.value) return;
    submitting.value = true;
    error.value = '';
    fieldErrors.value = {};

    try {
      if (!form.pet) {
        fieldErrors.value.pet = ['Select a pet.'];
        return;
      }

      if (!invoiceFile.value) {
        fieldErrors.value.invoice = ['Invoice file is required.'];
        return;
      }

      const createdClaim = await createClaimRequest({
        pet: Number(form.pet),
        invoice_date: form.invoice_date,
        date_of_event: form.date_of_event,
        amount: form.amount,
        invoice: invoiceFile.value,
      });

      await router.push({ path: '/app/claims', query: { created: String(createdClaim.id) } });
    } catch (exception) {
      const normalized = normalizeApiError(exception);
      error.value = normalized.message;
      fieldErrors.value = normalized.fieldErrors;
    } finally {
      submitting.value = false;
    }
  }

  return {
    form,
    invoiceFile,
    submitting,
    error,
    fieldError,
    setInvoiceFile,
    submit,
  };
}
