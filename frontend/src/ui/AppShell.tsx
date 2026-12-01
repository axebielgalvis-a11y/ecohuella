import { NavLink, Outlet } from 'react-router-dom'
import { useSession } from '../lib/session'
import { Icon, type IconName } from './Icon'

const LINKS: { to: string; text: string; icon: IconName; admin?: boolean }[] = [
  { to: '/', text: 'Mi huella', icon: 'home' },
  { to: '/registro', text: 'Registro diario', icon: 'list' },
  { to: '/retos', text: 'Retos', icon: 'flag' },
  { to: '/admin', text: 'Catálogo', icon: 'sliders', admin: true },
]

function initials(name: string) {
  return name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0].toUpperCase())
    .join('')
}

export function AppShell() {
  const { user, signOut } = useSession()
  const links = LINKS.filter((link) => !link.admin || user?.role === 'admin')

  const nav = (variant: 'top' | 'bottom') => (
    <nav className={`nav nav--${variant}`} aria-label="Secciones">
      {links.map((link) => (
        <NavLink key={link.to} to={link.to} end={link.to === '/'} className="nav__link">
          <Icon name={link.icon} size={variant === 'bottom' ? 22 : 18} />
          <span>{link.text}</span>
        </NavLink>
      ))}
    </nav>
  )

  return (
    <div className="shell">
      <header className="topbar">
        <div className="topbar__inner">
          <a href="/" className="wordmark">
            <Icon name="leaf" size={24} />
            EcoHuella
          </a>
          {nav('top')}
          <div className="who">
            <span className="who__avatar" aria-hidden="true">
              {user ? initials(user.name) : ''}
            </span>
            <span className="who__name">{user?.name}</span>
            <button type="button" className="who__exit" onClick={signOut}>
              <Icon name="logout" size={18} />
              <span className="sr-only">Cerrar sesión</span>
            </button>
          </div>
        </div>
      </header>
      <main className="page">
        <Outlet />
      </main>
      {nav('bottom')}
    </div>
  )
}
