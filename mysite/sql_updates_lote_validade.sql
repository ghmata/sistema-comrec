-- Adicionar colunas Lote e Data de Validade na tabela requisitions
-- Execute este script no banco de dados SQLite

-- Adicionar coluna Lote (texto, opcional)
ALTER TABLE requisitions ADD COLUMN lote VARCHAR(100);

-- Adicionar coluna Data de Validade (date, opcional)
ALTER TABLE requisitions ADD COLUMN data_validade DATE;

-- Verificar as alterações
SELECT sql FROM sqlite_master WHERE name = 'requisitions';
