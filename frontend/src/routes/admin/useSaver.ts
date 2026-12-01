import { useState } from 'react'
import { toProblem } from '../../lib/errors'

// Guarda con la API y conserva el mensaje y los errores por campo para el formulario
export function useSaver(afterSave: () => void) {
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState<string | null>(null)
  const [fields, setFields] = useState<Record<string, string>>({})

  const save = async (action: () => Promise<unknown>) => {
    setBusy(true)
    setMessage(null)
    setFields({})
    try {
      await action()
      afterSave()
      return true
    } catch (error) {
      const problem = toProblem(error)
      setMessage(problem.text)
      setFields(problem.fields)
      return false
    } finally {
      setBusy(false)
    }
  }

  return { busy, message, fields, save }
}
