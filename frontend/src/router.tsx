import { createBrowserRouter, Link, Navigate, Outlet, RouterProvider } from 'react-router-dom'
import { useSession } from './lib/session'
import { ActivitiesPage } from './routes/activities/ActivitiesPage'
import { AdminPage } from './routes/admin/AdminPage'
import { AuthPage } from './routes/auth/AuthPage'
import { ChallengesPage } from './routes/challenges/ChallengesPage'
import { HomePage } from './routes/home/HomePage'
import { AppShell } from './ui/AppShell'

function OnlySignedIn() {
  const { user } = useSession()
  return user ? <Outlet /> : <Navigate to="/entrar" replace />
}

function OnlySignedOut() {
  const { user } = useSession()
  return user ? <Navigate to="/" replace /> : <Outlet />
}

// RN-07: el catálogo solo lo administra el rol admin
function OnlyAdmin() {
  const { user } = useSession()
  return user?.role === 'admin' ? <Outlet /> : <Navigate to="/" replace />
}

function Missing() {
  return (
    <section className="missing">
      <h1>Esta página no existe</h1>
      <Link to="/" className="btn btn--solid">
        Volver a mi huella
      </Link>
    </section>
  )
}

const router = createBrowserRouter([
  {
    element: <OnlySignedOut />,
    children: [
      { path: '/entrar', element: <AuthPage mode="login" /> },
      { path: '/crear-cuenta', element: <AuthPage mode="register" /> },
    ],
  },
  {
    element: <OnlySignedIn />,
    children: [
      {
        element: <AppShell />,
        children: [
          { path: '/', element: <HomePage /> },
          { path: '/registro', element: <ActivitiesPage /> },
          { path: '/retos', element: <ChallengesPage /> },
          { element: <OnlyAdmin />, children: [{ path: '/admin', element: <AdminPage /> }] },
          { path: '*', element: <Missing /> },
        ],
      },
    ],
  },
])

export function AppRouter() {
  return <RouterProvider router={router} />
}
