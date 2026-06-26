import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { HelpCircle, Plus, X } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { createFaq, listFaqs } from '../api/faq'
import { EmptyState } from '../components/ui/EmptyState'
import { Pagination } from '../components/ui/Pagination'
import { CenteredSpinner } from '../components/ui/Spinner'

export function FaqPage() {
  const [page, setPage] = useState(1)
  const [isFormOpen, setIsFormOpen] = useState(false)
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [category, setCategory] = useState('')
  const queryClient = useQueryClient()

  const faqQuery = useQuery({
    queryKey: ['faq', page],
    queryFn: () => listFaqs({ page, page_size: 20 }),
  })

  const createMutation = useMutation({
    mutationFn: createFaq,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['faq'] })
      setQuestion('')
      setAnswer('')
      setCategory('')
      setIsFormOpen(false)
    },
  })

  function handleSubmit(event: FormEvent): void {
    event.preventDefault()
    createMutation.mutate({ question, answer, category: category || undefined })
  }

  const faqs = faqQuery.data?.items ?? []

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-end">
        <button
          type="button"
          onClick={() => setIsFormOpen((open) => !open)}
          className="inline-flex items-center gap-1.5 rounded-md bg-indigo-600 px-3 py-2 text-sm font-medium text-white hover:bg-indigo-500"
        >
          {isFormOpen ? <X className="h-4 w-4" /> : <Plus className="h-4 w-4" />}
          {isFormOpen ? 'Cancel' : 'Add FAQ'}
        </button>
      </div>

      {isFormOpen && (
        <form
          onSubmit={handleSubmit}
          className="space-y-3 rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900"
        >
          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700 dark:text-slate-300">Question</label>
            <input
              required
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              className="w-full rounded-md border border-slate-200 px-3 py-2 text-sm text-slate-900 focus:border-indigo-400 focus:outline-none focus:ring-1 focus:ring-indigo-400 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100"
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700 dark:text-slate-300">Answer</label>
            <textarea
              required
              rows={3}
              value={answer}
              onChange={(event) => setAnswer(event.target.value)}
              className="w-full rounded-md border border-slate-200 px-3 py-2 text-sm text-slate-900 focus:border-indigo-400 focus:outline-none focus:ring-1 focus:ring-indigo-400 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100"
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700 dark:text-slate-300">Category (optional)</label>
            <input
              value={category}
              onChange={(event) => setCategory(event.target.value)}
              className="w-full rounded-md border border-slate-200 px-3 py-2 text-sm text-slate-900 focus:border-indigo-400 focus:outline-none focus:ring-1 focus:ring-indigo-400 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100"
            />
          </div>
          <button
            type="submit"
            disabled={createMutation.isPending}
            className="w-full rounded-md bg-indigo-600 px-3 py-2 text-sm font-medium text-white hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {createMutation.isPending ? 'Saving…' : 'Save FAQ'}
          </button>
        </form>
      )}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
        {faqQuery.isLoading ? (
          <CenteredSpinner />
        ) : faqs.length === 0 ? (
          <EmptyState icon={HelpCircle} title="No FAQs yet" description="Add frequently asked questions for the agent to reference." />
        ) : (
          <div className="divide-y divide-slate-100 dark:divide-slate-800">
            {faqs.map((faq) => (
              <div key={faq.id} className="space-y-1 p-4">
                <div className="flex items-center justify-between gap-2">
                  <p className="text-sm font-semibold text-slate-800 dark:text-slate-100">{faq.question}</p>
                  {faq.category && (
                    <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs capitalize text-slate-500 dark:bg-slate-800 dark:text-slate-400">
                      {faq.category}
                    </span>
                  )}
                </div>
                <p className="text-sm text-slate-600 dark:text-slate-300">{faq.answer}</p>
              </div>
            ))}
          </div>
        )}
        {faqQuery.data && (
          <Pagination page={faqQuery.data.page} totalPages={faqQuery.data.total_pages} onPageChange={setPage} />
        )}
      </div>
    </div>
  )
}
