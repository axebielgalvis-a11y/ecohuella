-- Esquema de la base de datos de EcoHuella (PostgreSQL en Neon)
-- Se ejecuta en el editor SQL de Neon, si las tablas o los datos del catálogo ya existen no hace nada

CREATE TABLE IF NOT EXISTS users (
    id             SERIAL PRIMARY KEY,
    name           VARCHAR(100) NOT NULL,
    email          VARCHAR(150) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    role           VARCHAR(10)  NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    created_at     TIMESTAMP    NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS categories (
    id           SERIAL PRIMARY KEY,
    name         VARCHAR(50)  NOT NULL UNIQUE,
    description  VARCHAR(255) NOT NULL,
    icon         VARCHAR(30)  NOT NULL
);

CREATE TABLE IF NOT EXISTS emission_factors (
    id                SERIAL PRIMARY KEY,
    category_id       INTEGER       NOT NULL REFERENCES categories (id),
    name              VARCHAR(100)  NOT NULL,
    unit              VARCHAR(20)   NOT NULL,
    kg_co2_per_unit   NUMERIC(10,4) NOT NULL CHECK (kg_co2_per_unit >= 0),
    source            VARCHAR(200)  NOT NULL,
    active            BOOLEAN       NOT NULL DEFAULT TRUE,
    UNIQUE (category_id, name)
);

CREATE TABLE IF NOT EXISTS activities (
    id          SERIAL PRIMARY KEY,
    user_id     INTEGER       NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    -- RN-04: un factor con actividades no se puede borrar, solo desactivar
    factor_id   INTEGER       NOT NULL REFERENCES emission_factors (id) ON DELETE RESTRICT,
    quantity    NUMERIC(12,2) NOT NULL CHECK (quantity > 0),
    -- RN-01: lo calcula siempre el backend
    co2_kg      NUMERIC(14,4) NOT NULL CHECK (co2_kg >= 0),
    date        DATE          NOT NULL,
    note        VARCHAR(255),
    created_at  TIMESTAMP     NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS challenges (
    id             SERIAL PRIMARY KEY,
    title          VARCHAR(100)  NOT NULL UNIQUE,
    description    VARCHAR(255)  NOT NULL,
    category_id    INTEGER       NOT NULL REFERENCES categories (id),
    max_co2_kg     NUMERIC(10,2) NOT NULL CHECK (max_co2_kg >= 0),
    duration_days  SMALLINT      NOT NULL CHECK (duration_days BETWEEN 1 AND 90),
    active         BOOLEAN       NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS user_challenges (
    id            SERIAL PRIMARY KEY,
    user_id       INTEGER     NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    challenge_id  INTEGER     NOT NULL REFERENCES challenges (id),
    start_date    DATE        NOT NULL,
    end_date      DATE        NOT NULL,
    status        VARCHAR(15) NOT NULL DEFAULT 'in_progress' CHECK (status IN ('in_progress', 'completed', 'failed')),
    CHECK (end_date >= start_date)
);

-- RN-05: un usuario no puede tener el mismo reto en curso dos veces
CREATE UNIQUE INDEX IF NOT EXISTS uq_user_challenge_in_progress
    ON user_challenges (user_id, challenge_id) WHERE status = 'in_progress';

CREATE INDEX IF NOT EXISTS idx_activities_user_date ON activities (user_id, date DESC);
CREATE INDEX IF NOT EXISTS idx_factors_category ON emission_factors (category_id);

-- Catálogo inicial ----------------------------------------------------------

INSERT INTO categories (name, description, icon) VALUES
    ('Transporte',   'Desplazamientos en carro, moto, bus, bicicleta o a pie', 'car'),
    ('Energía',      'Consumo de electricidad y gas en el hogar',              'bolt'),
    ('Alimentación', 'Emisiones asociadas a lo que comes',                     'food'),
    ('Residuos',     'Basura que generas y lo que reciclas',                   'trash')
ON CONFLICT (name) DO NOTHING;

-- Valores de referencia para fines académicos, se pueden ajustar desde el panel de administración
INSERT INTO emission_factors (category_id, name, unit, kg_co2_per_unit, source)
SELECT c.id, f.name, f.unit, f.factor, f.source
  FROM (VALUES
    ('Transporte',   'Carro a gasolina',            'km',      0.1920, 'Valor de referencia IPCC'),
    ('Transporte',   'Moto',                        'km',      0.1030, 'Valor de referencia IPCC'),
    ('Transporte',   'Bus o transporte público',    'km',      0.1050, 'Valor de referencia IPCC'),
    ('Transporte',   'Bicicleta o a pie',           'km',      0.0000, 'Sin emisiones directas'),
    ('Energía',      'Electricidad (red Colombia)', 'kWh',     0.1260, 'Factor de referencia UPME'),
    ('Energía',      'Gas natural',                 'm³',      1.9800, 'Valor de referencia IPCC'),
    ('Alimentación', 'Carne de res',                'kg',     27.0000, 'Valor de referencia FAO'),
    ('Alimentación', 'Pollo',                       'kg',      6.9000, 'Valor de referencia FAO'),
    ('Alimentación', 'Comida vegetariana',          'porción', 0.5000, 'Valor de referencia FAO'),
    ('Residuos',     'Basura no reciclada',         'kg',      0.5800, 'Valor de referencia IPCC'),
    ('Residuos',     'Residuos reciclados',         'kg',      0.0200, 'Valor de referencia IPCC')
  ) AS f (category, name, unit, factor, source)
  JOIN categories c ON c.name = f.category
ON CONFLICT (category_id, name) DO NOTHING;

INSERT INTO challenges (title, description, category_id, max_co2_kg, duration_days)
SELECT r.title, r.description, c.id, r.max_co2, r.days
  FROM (VALUES
    ('Semana de movilidad limpia', 'Muévete 7 días solo en bicicleta o a pie, sin emisiones de transporte', 'Transporte',    0, 7),
    ('Ahorro de energía',          'No superes 45 kg de CO₂ en energía durante 30 días',                     'Energía',      45, 30),
    ('Mes con menos carne',        'Mantén tu alimentación por debajo de 45 kg de CO₂ en 30 días',           'Alimentación', 45, 30),
    ('Reciclador del mes',         'Genera menos de 8 kg de CO₂ en residuos durante 30 días',                'Residuos',      8, 30)
  ) AS r (title, description, category, max_co2, days)
  JOIN categories c ON c.name = r.category
ON CONFLICT (title) DO NOTHING;
