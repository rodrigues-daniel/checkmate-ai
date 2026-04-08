-- Schema for CheckMate AI - Reverse Study System

-- Disciplines table
CREATE TABLE IF NOT EXISTS disciplines (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Questions table
CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    statement TEXT NOT NULL,
    alternatives JSONB NOT NULL,
    correct_answer VARCHAR(10) NOT NULL,
    discipline_id INTEGER REFERENCES disciplines(id),
    answer_type VARCHAR(20) DEFAULT 'multiple_choice',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- User answers table
CREATE TABLE IF NOT EXISTS user_answers (
    id SERIAL PRIMARY KEY,
    question_id INTEGER REFERENCES questions(id),
    user_answer VARCHAR(10) NOT NULL,
    is_correct BOOLEAN NOT NULL,
    answered_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    mode VARCHAR(20) DEFAULT 'practice'
);

-- Error patterns table (analyzed by IA)
CREATE TABLE IF NOT EXISTS error_patterns (
    id SERIAL PRIMARY KEY,
    question_id INTEGER REFERENCES questions(id),
    user_answer VARCHAR(10) NOT NULL,
    correct_answer VARCHAR(10) NOT NULL,
    pattern_description TEXT NOT NULL,
    discipline_id INTEGER REFERENCES disciplines(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Simulation table
CREATE TABLE IF NOT EXISTS simulations (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    total_questions INTEGER NOT NULL,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(20) DEFAULT 'in_progress'
);

-- Simulation answers table
CREATE TABLE IF NOT EXISTS simulation_answers (
    id SERIAL PRIMARY KEY,
    simulation_id INTEGER REFERENCES simulations(id),
    question_id INTEGER REFERENCES questions(id),
    user_answer VARCHAR(10) NOT NULL,
    confidence VARCHAR(20) DEFAULT 'unsure',
    is_correct BOOLEAN,
    answered_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Review items table (for day 6 review)
CREATE TABLE IF NOT EXISTS review_items (
    id SERIAL PRIMARY KEY,
    question_id INTEGER REFERENCES questions(id),
    review_date DATE NOT NULL,
    keywords TEXT[],
    priority VARCHAR(20) DEFAULT 'normal',
    reviewed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_user_answers_question_id ON user_answers(question_id);
CREATE INDEX IF NOT EXISTS idx_user_answers_answered_at ON user_answers(answered_at);
CREATE INDEX IF NOT EXISTS idx_error_patterns_discipline_id ON error_patterns(discipline_id);
CREATE INDEX IF NOT EXISTS idx_simulation_answers_simulation_id ON simulation_answers(simulation_id);
CREATE INDEX IF NOT EXISTS idx_review_items_review_date ON review_items(review_date);

-- Insert default disciplines
INSERT INTO disciplines (name) VALUES 
    ('Controle Externo'),
    ('Direito Administrativo'),
    ('Direito Constitucional'),
    ('Contabilidade Pública'),
    ('Auditoria Governamental'),
    ('Língua Portuguesa'),
    ('Raciocínio Lógico'),
    ('Informática'),
    ('Administração Geral'),
    ('Administração Financeira')
ON CONFLICT (name) DO NOTHING;
