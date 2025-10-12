
from decimal import Decimal
from datetime import date
from langchain_ollama import OllamaEmbeddings
from database import get_db
from database.models import Users, Opportunity, WorkModeEnum, SeniorityEnum
from typing import List
import math

embeddings = OllamaEmbeddings(model="mxbai-embed-large")


def normalize(vec: List[float]) -> List[float]:
    """Normaliza o vetor para norma 1 (melhor p/ vector_cosine_ops)."""
    norm = math.sqrt(sum(x*x for x in vec)) or 1.0
    return [x / norm for x in vec]


users_seed = [
    {
        "full_name": "Ana Ribeiro",
        "email": "ana.ribeiro@example.com",
        "phone": "+5511990000001",
        "location_city": "São Paulo", "location_state": "SP", "location_country": "BR",
        "open_to_relocate": False,
        "work_mode_pref": WorkModeEnum.remote,
        "seniority_pref": SeniorityEnum.mid,
        "salary_expect_min": Decimal("12000.00"), "salary_expect_max": Decimal("18000.00"), "currency": "BRL",
        "availability_dt": date(2025, 11, 1),
        "years_experience": Decimal("4.0"),
        "profile_text": "Desenvolvedora backend Python/FastAPI, PostgreSQL, Redis, testes automatizados, Docker e CI/CD. Experiência com pgvector e recomendações.",
    },
    {
        "full_name": "Bruno Castro",
        "email": "bruno.castro@example.com",
        "phone": "+5511980000002",
        "location_city": "Rio de Janeiro", "location_state": "RJ", "location_country": "BR",
        "open_to_relocate": True,
        "work_mode_pref": WorkModeEnum.hybrid,
        "seniority_pref": SeniorityEnum.senior,
        "salary_expect_min": Decimal("18000.00"), "salary_expect_max": Decimal("25000.00"), "currency": "BRL",
        "availability_dt": None,
        "years_experience": Decimal("8.0"),
        "profile_text": "Engenheiro de dados: Spark, Airflow, Kafka, Data Lake, modelagem dimensional, orquestração e tuning em Postgres.",
    },
    {
        "full_name": "Carla Mendes",
        "email": "carla.mendes@example.com",
        "phone": "+351910000003",
        "location_city": "Lisboa", "location_state": None, "location_country": "PT",
        "open_to_relocate": False,
        "work_mode_pref": WorkModeEnum.remote,
        "seniority_pref": SeniorityEnum.lead,
        "salary_expect_min": Decimal("3500.00"), "salary_expect_max": Decimal("5000.00"), "currency": "EUR",
        "availability_dt": date(2025, 12, 1),
        "years_experience": Decimal("10.0"),
        "profile_text": "Tech Lead fullstack (React, TypeScript, Node), arquitetura de microsserviços, observabilidade e liderança de times.",
    },
    {
        "full_name": "Diego Santos",
        "email": "diego.santos@example.com",
        "phone": "+5548990000004",
        "location_city": "Florianópolis", "location_state": "SC", "location_country": "BR",
        "open_to_relocate": True,
        "work_mode_pref": WorkModeEnum.onsite,
        "seniority_pref": SeniorityEnum.junior,
        "salary_expect_min": Decimal("5000.00"), "salary_expect_max": Decimal("8000.00"), "currency": "BRL",
        "availability_dt": None,
        "years_experience": Decimal("1.5"),
        "profile_text": "Dev frontend júnior: HTML/CSS, React, Next.js básico, testes com Jest, acessibilidade e UX fundamental.",
    },
    {
        "full_name": "Elisa Ferreira",
        "email": "elisa.ferreira@example.com",
        "phone": "+349100000005",
        "location_city": "Madrid", "location_state": None, "location_country": "ES",
        "open_to_relocate": False,
        "work_mode_pref": WorkModeEnum.hybrid,
        "seniority_pref": SeniorityEnum.mid,
        "salary_expect_min": Decimal("2800.00"), "salary_expect_max": Decimal("3500.00"), "currency": "EUR",
        "availability_dt": date(2025, 10, 20),
        "years_experience": Decimal("3.0"),
        "profile_text": "QA Engineer: automação com Playwright e Cypress, CI, teste de API, performance e observabilidade.",
    },
]

db_gen = get_db()
db = next(db_gen)
try:
    for u in users_seed:
        context = (
            f"Nome: {u['full_name']}. "
            f"Seniority: {u['seniority_pref'].value}. "
            f"Modo de trabalho: {u['work_mode_pref'].value}. "
            f"Localização: {u['location_city'] or ''}, {u['location_state'] or ''}, {u['location_country'] or ''}. "
            f"Experiência: {u['years_experience']} anos. "
            f"Salário esperado: {u['salary_expect_min']} - {u['salary_expect_max']} {u['currency'] or ''}. "
            f"{u['profile_text'] or ''}"
        )
        vec = normalize(embeddings.embed_query(context))
        db.add(Users(
            full_name=u["full_name"],
            email=u["email"],
            phone=u["phone"],
            location_city=u["location_city"],
            location_state=u["location_state"],
            location_country=u["location_country"],
            open_to_relocate=u["open_to_relocate"],
            work_mode_pref=u["work_mode_pref"],
            seniority_pref=u["seniority_pref"],
            salary_expect_min=u["salary_expect_min"],
            salary_expect_max=u["salary_expect_max"],
            currency=(u["currency"].upper() if u["currency"] else None),
            availability_dt=u["availability_dt"],
            years_experience=u["years_experience"],
            profile_text=context,
            profile_embedding=vec,
        ))
    db.commit()
finally:
    try:
        next(db_gen)
    except StopIteration:
        pass

opportunities_seed = [
    {
        "title": "Backend Engineer (Python/FastAPI)",
        "company_name": "Recsys Labs",
        "work_mode": WorkModeEnum.remote,
        "seniority": SeniorityEnum.mid,
        "location_city": "São Paulo", "location_state": "SP", "location_country": "BR",
        "rate_min": Decimal("13000.00"), "rate_max": Decimal("19000.00"), "currency": "BRL",
        "description_text": "Construir APIs FastAPI, Postgres, Redis, testes, CI/CD. Diferencial: pgvector, busca vetorial, re-ranking híbrido e OpenTelemetry.",
        "is_active": True,
    },
    {
        "title": "Data Engineer (Kafka/Airflow)",
        "company_name": "DataFlow Co.",
        "work_mode": WorkModeEnum.hybrid,
        "seniority": SeniorityEnum.senior,
        "location_city": "Rio de Janeiro", "location_state": "RJ", "location_country": "BR",
        "rate_min": Decimal("20000.00"), "rate_max": Decimal("26000.00"), "currency": "BRL",
        "description_text": "Pipelines batch/streaming com Kafka e Airflow, otimização em Postgres, modelagem e qualidade de dados, observabilidade.",
        "is_active": True,
    },
    {
        "title": "Tech Lead Fullstack (React/Node)",
        "company_name": "ScaleUp Global",
        "work_mode": WorkModeEnum.remote,
        "seniority": SeniorityEnum.lead,
        "location_city": "Lisboa", "location_state": None, "location_country": "PT",
        "rate_min": Decimal("4500.00"), "rate_max": Decimal("6000.00"), "currency": "EUR",
        "description_text": "Liderar equipe fullstack, React/TypeScript, Node, microsserviços, boas práticas, mentoria e arquitetura moderna.",
        "is_active": True,
    },
    {
        "title": "SRE / DevOps",
        "company_name": "CloudCraft",
        "work_mode": WorkModeEnum.remote,
        "seniority": SeniorityEnum.senior,
        "location_city": "Austin", "location_state": "TX", "location_country": "US",
        "rate_min": Decimal("9000.00"), "rate_max": Decimal("13000.00"), "currency": "USD",
        "description_text": "Kubernetes, Terraform, observabilidade (Prometheus/Grafana), SLO/SLI, automação e resposta a incidentes.",
        "is_active": True,
    },
    {
        "title": "QA Engineer (Playwright/Cypress)",
        "company_name": "Quality First",
        "work_mode": WorkModeEnum.hybrid,
        "seniority": SeniorityEnum.mid,
        "location_city": "Madrid", "location_state": None, "location_country": "ES",
        "rate_min": Decimal("3000.00"), "rate_max": Decimal("3800.00"), "currency": "EUR",
        "description_text": "Automação de testes end-to-end, API e performance; integração contínua, análise de defeitos e melhoria contínua.",
        "is_active": True,
    },
]

db_gen = get_db()
db = next(db_gen)
try:
    for o in opportunities_seed:
        context = (
            f"Título: {o['title']}. Empresa: {o['company_name']}. "
            f"Seniority: {o['seniority'].value}. Modo de trabalho: {o['work_mode'].value}. "
            f"Localização: {o['location_city'] or ''}, {o['location_state'] or ''}, {o['location_country'] or ''}. "
            f"Faixa salarial: {o['rate_min']} - {o['rate_max']} {o['currency'] or ''}. "
            f"Descrição: {o['description_text'] or ''}"
        )
        vec = normalize(embeddings.embed_query(context))
        db.add(Opportunity(
            title=o["title"],
            company_name=o["company_name"],
            work_mode=o["work_mode"],
            seniority=o["seniority"],
            location_city=o["location_city"],
            location_state=o["location_state"],
            location_country=o["location_country"],
            rate_min=o["rate_min"],
            rate_max=o["rate_max"],
            currency=(o["currency"].upper() if o["currency"] else None),
            description_text=context,
            description_embedding=vec,
            is_active=o["is_active"],
        ))
    db.commit()
finally:
    try:
        next(db_gen)
    except StopIteration:
        pass

print("✅ Users e Opportunities inseridos com embeddings contextuais normalizados.")
