import { Area, AreaChart, CartesianGrid, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { MONTHLY_REFERENCE_KG } from '../../lib/categories'
import { kgShort, monthLabel, monthName } from '../../lib/format'
import type { Summary } from '../../lib/types'

export function MonthlyTrend({ months }: { months: Summary['by_month'] }) {
  const rows = months.map((m) => ({ ...m, label: monthLabel(m.month), name: monthName(m.month) }))

  return (
    <section className="panel">
      <h2 className="panel__title">Mes a mes</h2>
      <p className="panel__note">Tus emisiones de los últimos seis meses frente a la referencia de 2 t al año.</p>
      <div className="trend">
        <ResponsiveContainer width="100%" height={260}>
          <AreaChart data={rows} margin={{ top: 16, right: 12, left: -12, bottom: 0 }}>
            <defs>
              <linearGradient id="trendFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#4F7A5B" stopOpacity={0.45} />
                <stop offset="100%" stopColor="#4F7A5B" stopOpacity={0.04} />
              </linearGradient>
            </defs>
            <CartesianGrid vertical={false} stroke="#D5DDD7" />
            <XAxis dataKey="label" axisLine={false} tickLine={false} tick={{ fill: '#5B6E66', fontSize: 13 }} />
            <YAxis axisLine={false} tickLine={false} tick={{ fill: '#5B6E66', fontSize: 12 }} width={48} />
            <ReferenceLine y={MONTHLY_REFERENCE_KG} stroke="#C23E78" strokeDasharray="5 4" />
            <Tooltip
              formatter={(value) => [kgShort(Number(value)), 'Emisiones']}
              labelFormatter={(_, payload) => payload?.[0]?.payload.name ?? ''}
              contentStyle={{ borderRadius: 10, border: '1px solid #C8D3CC', fontFamily: 'inherit' }}
            />
            <Area type="monotone" dataKey="co2_kg" stroke="#163A31" strokeWidth={2.5} fill="url(#trendFill)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </section>
  )
}
