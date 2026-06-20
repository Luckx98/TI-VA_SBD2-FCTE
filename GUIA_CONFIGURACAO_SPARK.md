# Guia de Configuração — Apache Spark com Python (PySpark)

Projeto de **Big Data** para análise de dados cinematográficos (IMDb) usando [Apache Spark](https://spark.apache.org/) via **PySpark**.

---

## Pré-requisitos

| Requisito        | Versão recomendada | Verificação         |
| ---------------- | ------------------ | ------------------- |
| Python           | 3.9 ou superior    | `python3 --version` |
| Java (JDK)       | 11 ou 17           | `java -version`     |
| MySQL (opcional) | 8.0+               | `mysql --version`   |

> O Spark **exige Java**. No macOS, instale com Homebrew:
>
> ```bash
> brew install openjdk@17
> ```
>
> Depois configure o `JAVA_HOME` no arquivo `.env` (veja seção abaixo).

---

## 1. Clonar / entrar no projeto

```bash
cd /Users/lucasmacedo/Documents/UNB/SBD2/Exercicios/ti-va
```

---

## 2. Criar ambiente virtual Python

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

---

## 3. Instalar dependências

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Isso instala o **PySpark 3.5.4** e o **python-dotenv** para variáveis de ambiente.

---

## 4. Configurar variáveis de ambiente

Copie o exemplo e edite com suas credenciais:

```bash
cp .env.example .env
```

Conteúdo do `.env`:

```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_DATABASE=CineData_IMDb
MYSQL_USER=root
MYSQL_PASSWORD=sua_senha

JAVA_HOME=/Library/Java/JavaVirtualMachines/openjdk-17.jdk/Contents/Home
```

> Ajuste `JAVA_HOME` conforme sua instalação. Para descobrir no macOS:
>
> ```bash
> /usr/libexec/java_home -V
> ```

---

## 5. Iniciar o MySQL (obrigatório para `--fonte mysql`)

O erro `Connection refused` significa que o **servidor MySQL não está rodando** na porta configurada (padrão: `3306`).

### 5.1 Verificar se o MySQL está ativo

```bash
python scripts/verificar_mysql.py
```

Ou manualmente:

```bash
mysql -u root -p -e "SELECT 1;"
```

Se falhar com _Can't connect_, o serviço está parado.

### 5.2 Iniciar o MySQL no macOS

Você tem o MySQL instalado em `/usr/local/mysql`. Escolha **uma** opção:

**Opção A — Painel do sistema (mais fácil)**

1. Abra **Ajustes do Sistema** (System Settings)
2. Procure **MySQL** na barra lateral (ou use a busca)
3. Clique em **Start MySQL Server**

**Opção B — Terminal**

```bash
sudo /usr/local/mysql/support-files/mysql.server start
```

Para parar depois:

```bash
sudo /usr/local/mysql/support-files/mysql.server stop
```

**Opção C — Iniciar automaticamente ao ligar o Mac**

```bash
sudo /usr/local/mysql/support-files/mysql.server install
```

### 5.3 Configurar senha no `.env`

Edite o arquivo `.env` e troque o placeholder pela sua senha real do MySQL:

```env
MYSQL_PASSWORD=sua_senha_real_aqui
```

> Se você nunca definiu senha do root, tente vazio ou a senha que configurou na instalação.

### 5.4 Criar e popular o banco `CineData_IMDb`

Os scripts SQL ficam na pasta **`sql/`** do projeto:

| Arquivo                                       | Função               |
| --------------------------------------------- | -------------------- |
| `sql/ti-bd_FISICO_LucasBarboza_190091720.sql` | Cria banco e tabelas |
| `sql/ti-bd_POPULA_LucasBarboza_190091720.sql` | Insere os dados      |

Com o MySQL rodando:

```bash
bash scripts/preparar_banco.sh
```

Ou manualmente:

```bash
mysql -u root -p < sql/ti-bd_FISICO_LucasBarboza_190091720.sql
mysql -u root -p < sql/ti-bd_POPULA_LucasBarboza_190091720.sql
```

Verifique:

```bash
mysql -u root -p -e "USE CineData_IMDb; SHOW TABLES;"
```

---

## 6. Executar análises com Spark

### 6.1 Análise do CSV (não precisa de MySQL)

O arquivo `world_imdb_movies_top_movies_per_year.csv` (~33.600 registros) já está no projeto.

```bash
source .venv/bin/activate
python scripts/analise_imdb.py --fonte csv
```

Saídas esperadas:

- Total de filmes
- Média de rating IMDb por década
- Top 10 países
- Filmes com indicação ao Oscar

### 6.2 Análise do MySQL via JDBC

Checklist antes de rodar:

1. MySQL **iniciado** (`python scripts/verificar_mysql.py`)
2. Senha correta no `.env`
3. Banco `CineData_IMDb` **criado e populado**

```bash
python scripts/verificar_mysql.py
python scripts/analise_imdb.py --fonte mysql
```

O Spark baixa automaticamente o conector JDBC MySQL na primeira execução com `--fonte mysql` (`com.mysql:mysql-connector-j:8.3.0`). A análise via CSV **não** exige esse download.

---

## 7. Usar o PySpark interativamente

```bash
source .venv/bin/activate
export JAVA_HOME=/Library/Java/JavaVirtualMachines/openjdk-17.jdk/Contents/Home
pyspark
```

Exemplo no shell interativo:

```python
df = spark.read.option("header", True).option("inferSchema", True).csv("world_imdb_movies_top_movies_per_year.csv")
df.printSchema()
df.groupBy("year").count().orderBy("year").show()
```

---

## 8. Estrutura do projeto

```
ti-va/
├── config/
│   └── spark_session.py      # Factory da SparkSession
├── scripts/
│   ├── analise_imdb.py       # Script de análise (CSV ou MySQL)
│   ├── preparar_banco.sh     # Cria e popula CineData_IMDb
│   └── verificar_mysql.py    # Checagem de conexão MySQL
├── sql/
│   ├── ti-bd_FISICO_LucasBarboza_190091720.sql   # DDL (estrutura)
│   └── ti-bd_POPULA_LucasBarboza_190091720.sql   # DML (carga de dados)
├── world_imdb_movies_top_movies_per_year.csv
├── requirements.txt
├── .env.example
├── GUIA_CONFIGURACAO_SPARK.md
└── APRESENTACAO_BASE_DADOS_MYSQL.md
```

---

## 9. Solução de problemas

### `Unable to locate a Java Runtime`

Configure o `JAVA_HOME` no `.env` ou exporte no terminal:

```bash
export JAVA_HOME=/Library/Java/JavaVirtualMachines/openjdk-17.jdk/Contents/Home
export PATH="$JAVA_HOME/bin:$PATH"
```

### Erro de conexão com MySQL (`Connection refused`)

1. Inicie o MySQL: `sudo /usr/local/mysql/support-files/mysql.server start`
2. Confirme a porta: `python scripts/verificar_mysql.py`
3. Ajuste `MYSQL_PASSWORD` no `.env`
4. Crie o banco se necessário: `bash scripts/preparar_banco.sh`

### Erro `Access denied for user 'root'` (1045)

O MySQL **não permite ver a senha** — ela fica armazenada de forma criptografada. Você só pode **descobrir a senha inicial** (se ainda existir no log) ou **definir uma nova**.

#### Tentativa 1 — Senha temporária da instalação

Na primeira instalação, o MySQL gera uma senha temporária no log:

```bash
sudo grep 'temporary password' /usr/local/mysql/data/*.err
```

Se aparecer algo como `root@localhost: AbCdEf123!`, use essa senha. Depois o MySQL pode pedir para trocá-la no primeiro login.

#### Tentativa 2 — Entrar sem senha

Algumas instalações locais ficam sem senha:

```bash
mysql -u root -e "SELECT 1;"
```

Se funcionar, defina uma senha nova:

```sql
ALTER USER 'root'@'localhost' IDENTIFIED BY 'MinhaSenha123!';
```

#### Tentativa 3 — Reset completo da senha (macOS)

Execute no terminal, **linha a linha**:

```bash
# 1. Parar o MySQL
sudo /usr/local/mysql/support-files/mysql.server stop

# 2. Subir em modo seguro (sem validar senha)
sudo /usr/local/mysql/bin/mysqld_safe --skip-grant-tables --skip-networking &
```

Aguarde ~5 segundos e abra **outro terminal**:

```bash
# 3. Conectar sem senha
mysql -u root
```

No prompt `mysql>`, execute:

```sql
FLUSH PRIVILEGES;
ALTER USER 'root'@'localhost' IDENTIFIED BY 'MinhaSenha123!';
EXIT;
```

Volte ao primeiro terminal:

```bash
# 4. Encerrar o modo seguro e reiniciar normalmente
sudo killall mysqld
sudo /usr/local/mysql/support-files/mysql.server start
```

Teste:

```bash
mysql -u root -p -e "SELECT 1;"
```

#### Depois do reset — atualize o `.env`

```env
MYSQL_PASSWORD=MinhaSenha123!
```

E valide:

```bash
python scripts/verificar_mysql.py
```

### Download lento do conector JDBC

Na primeira execução com `--fonte mysql`, o Spark baixa o JAR via Maven. Aguarde ou use rede estável.

### Memória insuficiente

Aumente a memória do driver em `config/spark_session.py`:

```python
.config("spark.driver.memory", "4g")
```

---

## 10. Referências

- [Apache Spark — Documentação oficial](https://spark.apache.org/docs/latest/)
- [PySpark — Getting Started](https://spark.apache.org/docs/latest/api/python/getting_started/index.html)
- [Spark SQL — JDBC](https://spark.apache.org/docs/latest/sql-data-sources-jdbc.html)
- [IMDb Non-Commercial Datasets](https://developer.imdb.com/non-commercial-datasets/)
