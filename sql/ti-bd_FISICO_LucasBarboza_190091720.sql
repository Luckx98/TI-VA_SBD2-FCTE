-- =====  <<  ti-bd_scriptsBasicos >>  =====
-- 
--        SCRIPT DE CRIACAO (DDL)
--
-- Data Criacao ...........: 29/04/2026
-- Autor(es) ..............: Mariana Silva e Lucas Barboza
-- Banco de Dados .........: MySQL 8.0
-- Base de Dados (nome) ...: DB_Filmes_IMDb
--
-- PROJETO => 01 Base de Dados
--         => 11 Tabelas
-- 
-- ULTIMAS ATUALIZACOES
--   29/04/2026 => Adicionando tabelas, atributos e relacionamentos 
-- ---------------------------------------------------------

CREATE DATABASE IF NOT EXISTS CineData_IMDb;
USE CineData_IMDb;

CREATE TABLE DIRETOR (
    idDiretor INT(11) NOT NULL,
    nome VARCHAR(100) NOT NULL,
    CONSTRAINT DIRETOR_PK PRIMARY KEY (idDiretor)
) ENGINE InnoDB;

CREATE TABLE GENERO (
    idGenero INT(11) NOT NULL,
    nomeGenero VARCHAR(50) NOT NULL,
    CONSTRAINT GENERO_PK PRIMARY KEY (idGenero)
) ENGINE InnoDB;

CREATE TABLE FILME (
    idFilme INT(11) NOT NULL,
    titulo VARCHAR(200) NOT NULL,
    anoLancamento INT(4) NOT NULL,
    idDiretor INT(11) NOT NULL,
    CONSTRAINT FILME_PK PRIMARY KEY (idFilme),
    CONSTRAINT FILME_DIRETOR_FK FOREIGN KEY (idDiretor)
        REFERENCES DIRETOR(idDiretor)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT
) ENGINE InnoDB;

CREATE TABLE AVALIACAO (
    idAvaliacao INT(11) NOT NULL,
    nota DECIMAL(3,1) NOT NULL, -- Corrigido para decimal conforme o dicionário (3,1) 
    idFilme INT(11) NOT NULL,
    CONSTRAINT AVALIACAO_PK PRIMARY KEY (idAvaliacao),
    CONSTRAINT AVALIACAO_FILME_FK FOREIGN KEY (idFilme)
        REFERENCES FILME(idFilme)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT
) ENGINE InnoDB;

CREATE TABLE FILME_GENERO (
    idFilme INT(11) NOT NULL,
    idGenero INT(11) NOT NULL,
    CONSTRAINT FILME_GENERO_PK PRIMARY KEY (idFilme, idGenero),
    CONSTRAINT FILME_GENERO_FILME_FK FOREIGN KEY (idFilme)
        REFERENCES FILME(idFilme)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT,
    CONSTRAINT FILME_GENERO_GENERO_FK FOREIGN KEY (idGenero)
        REFERENCES GENERO(idGenero)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT
) ENGINE InnoDB;