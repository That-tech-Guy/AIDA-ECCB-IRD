"""Deterministic service-orchestration layer for the A.I.D.A. Flask chatbot.

The agent layer does not make tax decisions or perform account actions. It
classifies the visitor's service pathway from their own words, maintains light
continuity across follow-ups, suggests safe query-specific next actions, and
records anonymous pathway events for IRD staff analytics.
"""

from __future__ import annotations

import csv
import json
import re
import threading
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

APP_FOLDER = Path(__file__).resolve().parent
DATA_FOLDER = APP_FOLDER / "data"
PATHWAYS_FILE = DATA_FOLDER / "conversation_pathways.json"
AGENT_EVENTS_FILE = DATA_FOLDER / "agent_events.csv"

EVENT_COLUMNS = [
    "timestamp",
    "session_id",
    "response_id",
    "event_type",
    "pathway_id",
    "pathway_title",
    "action_id",
    "action_kind",
    "action_label",
    "intent_confidence",
    "attention_signal",
]

_EVENT_LOCK = threading.RLock()

_TRANSLATIONS = {
    "es": {
        "Ask IRD staff": "Hablar con personal de IRD",
        "Ask about my account": "Consultar mi cuenta con IRD",
        "Chat with IRD": "Chatear con IRD",
        "Directions to IRD": "Cómo llegar a IRD",
        "Browse all forms": "Ver todos los formularios",
        "Help me choose a form": "Ayúdame a elegir un formulario",
        "Show related forms": "Mostrar formularios relacionados",
        "Show the form": "Mostrar el formulario",
        "Which USL form do I need?": "¿Qué formulario USL necesito?",
        "Estimate my USL": "Estimar mi USL",
        "USL payment and deadline": "Pago y fecha límite de USL",
        "Register for GST": "Registrarme para GST",
        "File a GST return": "Presentar una declaración GST",
        "Cancel GST registration": "Cancelar el registro GST",
        "GST payment options": "Opciones de pago de GST",
        "Pay Property Tax": "Pagar el Impuesto sobre la Propiedad",
        "Property Tax deadlines": "Fechas límite del Impuesto sobre la Propiedad",
        "I want to object": "Quiero presentar una objeción",
        "Register a new business": "Registrar un nuevo negocio",
        "Renew my business licence": "Renovar mi licencia comercial",
        "Close a business": "Cerrar un negocio",
        "Renew a vehicle licence": "Renovar una licencia de vehículo",
        "Transfer a vehicle": "Transferir un vehículo",
        "Register a vehicle": "Registrar un vehículo",
        "Driver licence help": "Ayuda con licencia de conducir",
        "Apply for a liquor licence": "Solicitar una licencia de licores",
        "Renew a liquor licence": "Renovar una licencia de licores",
        "Special liquor licence": "Licencia especial de licores",
        "Show payment options": "Mostrar opciones de pago",
        "Pay by card": "Pagar con tarjeta",
        "Payment receipt help": "Ayuda con recibos de pago",
        "Office hours": "Horario de oficina",
        "IRD phone and email": "Teléfono y correo de IRD",
        "Certificate of Good Standing": "Certificado de Buena Situación Fiscal",
        "Objection or appeal": "Objeción o apelación",
    },
    "zh": {
        "Ask IRD staff": "联系 IRD 工作人员",
        "Ask about my account": "向 IRD 咨询我的账户",
        "Chat with IRD": "与 IRD 聊天",
        "Directions to IRD": "前往 IRD 的路线",
        "Browse all forms": "浏览所有表格",
        "Help me choose a form": "帮我选择表格",
        "Show related forms": "显示相关表格",
        "Show the form": "显示表格",
        "Which USL form do I need?": "我需要哪份 USL 表格？",
        "Estimate my USL": "估算我的 USL",
        "USL payment and deadline": "USL 付款与截止日期",
        "Register for GST": "注册 GST",
        "File a GST return": "提交 GST 申报",
        "Cancel GST registration": "取消 GST 注册",
        "GST payment options": "GST 付款方式",
        "Pay Property Tax": "缴纳房产税",
        "Property Tax deadlines": "房产税截止日期",
        "I want to object": "我要提出异议",
        "Register a new business": "注册新企业",
        "Renew my business licence": "续期营业执照",
        "Close a business": "关闭企业",
        "Renew a vehicle licence": "续期车辆牌照",
        "Transfer a vehicle": "车辆过户",
        "Register a vehicle": "登记车辆",
        "Driver licence help": "驾驶执照帮助",
        "Apply for a liquor licence": "申请酒类执照",
        "Renew a liquor licence": "续期酒类执照",
        "Special liquor licence": "特别酒类执照",
        "Show payment options": "显示付款方式",
        "Pay by card": "银行卡付款",
        "Payment receipt help": "付款收据帮助",
        "Office hours": "办公时间",
        "IRD phone and email": "IRD 电话和电子邮件",
        "Certificate of Good Standing": "良好信誉证明",
        "Objection or appeal": "异议或上诉",
    },
}

_PATHWAY_TITLE_TRANSLATIONS = {
    "es": {
        "Universal Social Levy": "Contribución Social Universal (USL)",
        "Goods and Services Tax": "Impuesto sobre Bienes y Servicios (GST)",
        "Property Tax": "Impuesto sobre la Propiedad",
        "Business Registration & Licensing": "Registro y licencias comerciales",
        "Vehicle & Driver Licensing": "Licencias de vehículos y conductores",
        "Liquor Licensing": "Licencias de licores",
        "Payments & Account Questions": "Pagos y consultas de cuenta",
        "Forms & Applications": "Formularios y solicitudes",
        "Contact & Visit IRD": "Contacto y visita a IRD",
        "Compliance & Good Standing": "Cumplimiento y buena situación fiscal",
    },
    "zh": {
        "Universal Social Levy": "全民社会征费（USL）",
        "Goods and Services Tax": "商品与服务税（GST）",
        "Property Tax": "房产税",
        "Business Registration & Licensing": "企业注册与执照",
        "Vehicle & Driver Licensing": "车辆与驾驶执照",
        "Liquor Licensing": "酒类执照",
        "Payments & Account Questions": "付款与账户问题",
        "Forms & Applications": "表格与申请",
        "Contact & Visit IRD": "联系及前往 IRD",
        "Compliance & Good Standing": "合规与良好信誉",
    },
}

_ACCOUNT_EN = re.compile(
    r"\b(my|mine|our|ours)\b.{0,50}\b(balance|account|owe|owed|refund|arrears|tax id|tin|receipt|status)\b",
    re.IGNORECASE,
)
_HUMAN_EN = re.compile(
    r"\b(agent|human|person|officer|representative|staff|live chat|customer service|speak to|talk to|contact someone)\b",
    re.IGNORECASE,
)
_DISPUTE_EN = re.compile(
    r"\b(dispute|object|objection|appeal|wrong assessment|incorrect assessment|complaint)\b",
    re.IGNORECASE,
)
_FRUSTRATION_EN = re.compile(
    r"\b(you did not answer|you didn't answer|not helpful|didn't help|did not help|still don't understand|still do not understand|that is wrong|that's wrong|wrong answer|speak to someone|this isn't helping|this is not helping)\b",
    re.IGNORECASE,
)
_CONTINUATION_EN_ES = re.compile(
    r"^(and|also|what about|how about|then|next|yes|no|okay|ok|that|it|this|why|when|where|which|y|también|entonces|siguiente|sí|si|no|eso|esto|por qué|cuando|cuándo|dónde|cual|cuál)\b",
    re.IGNORECASE,
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe(value: Any, limit: int = 180) -> str:
    return str(value or "").strip()[:limit]


def load_pathways() -> list[dict[str, Any]]:
    try:
        payload = json.loads(PATHWAYS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    pathways = payload.get("pathways", []) if isinstance(payload, dict) else []
    return [item for item in pathways if isinstance(item, dict)]


def _normalise(text: Any) -> str:
    # Keep Unicode letters so Spanish accents and Chinese service terms remain
    # available to the deterministic intent classifier.
    value = str(text or "").lower().replace("license", "licence")
    value = re.sub(r"[^\w\s'’-]", " ", value, flags=re.UNICODE)
    return re.sub(r"\s+", " ", value).strip()


def _question_score(pathway: dict[str, Any], question: str) -> float:
    question_text = _normalise(question)
    if not question_text:
        return 0.0
    question_tokens = set(question_text.split())
    best = 0.0
    for raw_trigger in pathway.get("triggers", []):
        trigger = _normalise(raw_trigger)
        if not trigger:
            continue
        current = 0.0
        if trigger in question_text:
            current = 7.0 if " " in trigger or len(trigger) >= 4 else 4.0
        else:
            trigger_tokens = [token for token in trigger.split() if len(token) > 1]
            if len(trigger_tokens) >= 2 and all(token in question_tokens for token in trigger_tokens):
                # Natural filler words (for example, “transfer my car”) should
                # still count as a strong service match.
                current = 6.25
        best = max(best, current)
    # Generic form language is useful only when no named service is stronger.
    if pathway.get("id") == "forms":
        best *= 0.72
    return best

def _answer_score(pathway: dict[str, Any], answer: str) -> float:
    # Answer text is only a weak fallback. It must never let A.I.D.A.'s own
    # mention of "form" override the visitor's actual GST/vehicle/etc. intent.
    if pathway.get("id") == "forms":
        return 0.0
    answer_text = _normalise(answer)
    if not answer_text:
        return 0.0
    score = 0.0
    for raw_trigger in pathway.get("triggers", []):
        trigger = _normalise(raw_trigger)
        if trigger and trigger in answer_text:
            score += 0.35
    return min(score, 1.4)


def _is_continuation(question: str) -> bool:
    text = _normalise(question)
    if not text:
        return False
    if _CONTINUATION_EN_ES.search(text):
        return True
    return any(text.startswith(prefix) for prefix in (
        "然后", "还有", "那么", "下一步", "接下来", "是", "否", "为什么", "什么时候", "哪里", "哪个", "这个", "那个"
    ))


def _pathway_title(pathway: dict[str, Any], language: str) -> str:
    title = _safe(pathway.get("title"), 120)
    return _PATHWAY_TITLE_TRANSLATIONS.get(language, {}).get(title, title)


def classify_pathway(question: str, answer: str = "", active_pathway: str = "") -> dict[str, Any] | None:
    pathways = load_pathways()
    if not pathways:
        return None

    q_scored = [(pathway, _question_score(pathway, question)) for pathway in pathways]
    q_scored.sort(key=lambda item: (item[1], item[0].get("id") != "forms"), reverse=True)
    best_pathway, best_question_score = q_scored[0]

    active = next((item for item in pathways if item.get("id") == active_pathway), None)
    active_question_score = _question_score(active, question) if active else 0.0

    # If the visitor explicitly names another service, switch. Otherwise short
    # follow-ups such as "what do I need next?" stay in the active journey.
    if active and (
        (best_question_score < 4.0 and (_is_continuation(question) or len(_normalise(question).split()) <= 7))
        or (active_question_score > 0 and active_question_score >= best_question_score)
    ):
        best_pathway = active
        best_score = max(active_question_score, 2.25)
    elif best_question_score > 0:
        best_score = best_question_score
    else:
        answer_scored = [(pathway, _answer_score(pathway, answer)) for pathway in pathways]
        answer_scored.sort(key=lambda item: item[1], reverse=True)
        best_pathway, best_score = answer_scored[0]

    if best_score <= 0:
        return None

    confidence = min(0.98, round(0.48 + (best_score * 0.055), 2))
    return {
        "id": _safe(best_pathway.get("id"), 80),
        "title": _safe(best_pathway.get("title"), 120),
        "confidence": confidence,
        "actions": list(best_pathway.get("actions", [])),
    }


def _contains_any(text: str, terms: tuple[str, ...]) -> bool:
    normal = _normalise(text)
    return any(_normalise(term) in normal for term in terms if term)


def detect_attention_signal(question: str, answer: str) -> str:
    if _HUMAN_EN.search(question) or _contains_any(question, (
        "hablar con una persona", "hablar con personal", "agente", "representante", "servicio al cliente", "chat en vivo",
        "人工", "工作人员", "客服", "真人", "联系人员", "在线客服",
    )):
        return "human_requested"
    if _ACCOUNT_EN.search(question) or _contains_any(question, (
        "mi cuenta", "mi saldo", "mi reembolso", "mi recibo", "cuánto debo", "estado de mi cuenta",
        "我的账户", "我的余额", "我的退款", "我的收据", "我欠", "账户状态",
    )):
        return "account_specific"
    if _FRUSTRATION_EN.search(question) or _contains_any(question, (
        "no me ayudó", "no me ayuda", "no respondió", "respuesta incorrecta", "sigo sin entender",
        "没有帮助", "没回答", "回答错误", "还是不明白", "这没有用",
    )):
        return "frustrated_or_unresolved"
    if _DISPUTE_EN.search(question) or _contains_any(question, (
        "objeción", "apelación", "disputa", "evaluación incorrecta", "queja",
        "异议", "上诉", "争议", "评估错误", "投诉",
    )):
        return "dispute_or_objection"
    if _contains_any(answer, (
        "cannot verify", "can't verify", "cannot access", "can't access", "do not have access", "unverified",
        "no puedo verificar", "no tengo acceso", "no se puede verificar",
        "无法核实", "无法验证", "无法访问", "没有权限查看",
    )):
        return "unverified_or_account_limited"
    return ""


def _localise(label: str, language: str) -> str:
    return _TRANSLATIONS.get(language, {}).get(label, label)


def _copy_action(action: dict[str, Any], language: str) -> dict[str, str]:
    label = _safe(action.get("label"), 100)
    return {
        "id": _safe(action.get("id"), 80),
        "kind": _safe(action.get("kind"), 40),
        "label": _localise(label, language),
        "prompt": _safe(action.get("prompt"), 500),
    }


def _rank_actions_for_question(actions: list[dict[str, Any]], question: str) -> list[dict[str, Any]]:
    text = _normalise(question)
    question_tokens = set(text.split())
    stop_words = {
        "a", "an", "and", "are", "do", "for", "how", "i", "is", "me", "my", "of", "the", "to", "what", "which", "with", "you", "your",
        "de", "el", "la", "los", "las", "un", "una", "y", "que", "qué", "como", "cómo", "mi", "para", "por",
    }
    tokens = {token for token in question_tokens if len(token) > 2 and token not in stop_words}

    # Detect the visitor's operation before ranking nouns. This prevents a
    # phrase like “cancel my GST registration” from being mistaken for a new
    # registration simply because both contain the word “registration”.
    operations = [
        ("cancel", ("cancel", "deregister", "cancellation", "cancelar", "dar de baja", "注销", "取消")),
        ("renew", ("renew", "renewal", "renovar", "renovación", "续期", "更新")),
        ("transfer", ("transfer", "transferir", "过户")),
        ("object", ("object", "objection", "appeal", "objeción", "apelación", "异议", "上诉")),
        ("close", ("close", "closure", "cerrar", "cierre", "关闭", "停业")),
        ("pay", ("pay", "payment", "pagar", "pago", "付款", "缴纳", "缴税")),
        ("register", ("register", "registration", "registrar", "registro", "注册", "登记")),
        ("return", ("return", "file", "declaration", "presentar", "declaración", "申报", "提交")),
        ("direction", ("direction", "directions", "route", "location", "dónde", "ruta", "ubicación", "路线", "位置", "哪里")),
        ("hours", ("hours", "open", "close time", "horario", "abre", "cierra", "时间", "几点")),
    ]
    detected_operation = ""
    for operation, terms in operations:
        if any(_normalise(term) in text for term in terms):
            detected_operation = operation
            break

    ranked: list[tuple[float, int, dict[str, Any]]] = []
    for index, action in enumerate(actions):
        best_keyword = 0.0
        for raw_keyword in action.get("keywords", []):
            keyword = _normalise(raw_keyword)
            if not keyword:
                continue
            if keyword in text:
                best_keyword = max(best_keyword, 18.0 + min(len(keyword), 30) * 0.12)
                continue
            keyword_tokens = [token for token in keyword.split() if len(token) > 1]
            if len(keyword_tokens) >= 2 and all(token in question_tokens for token in keyword_tokens):
                best_keyword = max(best_keyword, 15.0 + min(len(keyword), 30) * 0.1)
        action_text = _normalise(f"{action.get('label', '')} {action.get('prompt', '')}")
        overlap = sum(1.0 for token in tokens if token in action_text)
        score = best_keyword + overlap
        action_id = _normalise(action.get("id", ""))
        operation_aliases = {
            "cancel": ("cancel", "deregister"),
            "renew": ("renew",),
            "transfer": ("transfer",),
            "object": ("object", "appeal"),
            "close": ("close", "closure"),
            "pay": ("pay", "payment"),
            "register": ("register",),
            "return": ("return", "file"),
            "direction": ("direction", "visit"),
            "hours": ("hours",),
        }
        if detected_operation and any(alias in action_id for alias in operation_aliases.get(detected_operation, ())):
            score += 24.0
        if action.get("kind") == "live_chat":
            score -= 0.75
        ranked.append((score, -index, action))
    ranked.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [item[2] for item in ranked]

def build_agent_plan(
    question: str,
    answer: str,
    matched_forms: list[dict[str, Any]] | None = None,
    language: str = "en",
    active_pathway: str = "",
) -> dict[str, Any]:
    language = language if language in {"en", "es", "zh"} else "en"
    pathway = classify_pathway(question, answer, active_pathway)
    attention_signal = detect_attention_signal(question, answer)
    actions: list[dict[str, str]] = []

    if pathway:
        raw_actions = [item for item in pathway.get("actions", []) if isinstance(item, dict)]
        raw_actions = _rank_actions_for_question(raw_actions, question)
        actions = [_copy_action(item, language) for item in raw_actions][:3]

    promote_human = attention_signal in {
        "human_requested", "account_specific", "unverified_or_account_limited", "frustrated_or_unresolved",
    }
    if promote_human:
        human_action = {
            "id": "agent-human-handoff",
            "kind": "live_chat",
            "label": _localise("Ask IRD staff", language),
            "prompt": "I need help from an IRD officer with this question.",
        }
        actions = [human_action] + [item for item in actions if item.get("kind") != "live_chat"]
        actions = actions[:3]

    if matched_forms:
        actions = [item for item in actions if item.get("kind") != "all_forms"][:3]

    if not pathway and not actions:
        return {"pathway": None, "actions": [], "attention_signal": attention_signal, "agent_context": ""}

    pathway_payload = None
    if pathway:
        canonical = pathway["title"]
        pathway_payload = {
            "id": pathway["id"],
            "title": _PATHWAY_TITLE_TRANSLATIONS.get(language, {}).get(canonical, canonical),
            "canonical_title": canonical,
            "confidence": pathway["confidence"],
            "stage": "guided_next_step",
        }

    context_lines = []
    if pathway:
        context_lines.append(
            f"Likely service pathway: {pathway['title']} (confidence {pathway['confidence']:.2f}). Keep follow-up guidance specific to the visitor's stated task."
        )
    if attention_signal:
        context_lines.append(
            "The visitor may need staff assistance or account-specific handling. Do not imply access to private taxpayer records; explain the limitation briefly and give the safest next step."
        )
    context_lines.append(
        "Answer the current question first. Do not tell the visitor to click buttons; the interface will separately offer only the most relevant next-step actions."
    )

    return {
        "pathway": pathway_payload,
        "actions": actions,
        "attention_signal": attention_signal,
        "agent_context": "\n".join(context_lines),
    }


def ensure_event_file() -> None:
    DATA_FOLDER.mkdir(parents=True, exist_ok=True)
    if AGENT_EVENTS_FILE.exists() and AGENT_EVENTS_FILE.stat().st_size > 0:
        return
    with _EVENT_LOCK:
        if AGENT_EVENTS_FILE.exists() and AGENT_EVENTS_FILE.stat().st_size > 0:
            return
        with AGENT_EVENTS_FILE.open("w", encoding="utf-8-sig", newline="") as handle:
            csv.DictWriter(handle, fieldnames=EVENT_COLUMNS).writeheader()


def log_agent_event(**values: Any) -> None:
    try:
        ensure_event_file()
    except OSError:
        # Agent telemetry must never make the public chatbot fail.
        return

    row = {
        "timestamp": _now(),
        "session_id": _safe(values.get("session_id"), 120),
        "response_id": _safe(values.get("response_id"), 120),
        "event_type": _safe(values.get("event_type"), 40),
        "pathway_id": _safe(values.get("pathway_id"), 80),
        "pathway_title": _safe(values.get("pathway_title"), 120),
        "action_id": _safe(values.get("action_id"), 80),
        "action_kind": _safe(values.get("action_kind"), 40),
        "action_label": _safe(values.get("action_label"), 120),
        "intent_confidence": _safe(values.get("intent_confidence"), 20),
        "attention_signal": _safe(values.get("attention_signal"), 80),
    }
    try:
        with _EVENT_LOCK:
            with AGENT_EVENTS_FILE.open("a", encoding="utf-8-sig", newline="") as handle:
                csv.DictWriter(handle, fieldnames=EVENT_COLUMNS).writerow(row)
    except OSError:
        return


def log_plan_impression(
    plan: dict[str, Any],
    session_id: str,
    response_id: str,
) -> None:
    pathway = plan.get("pathway") or {}
    log_agent_event(
        session_id=session_id,
        response_id=response_id,
        event_type="assessment",
        pathway_id=pathway.get("id"),
        pathway_title=pathway.get("title"),
        intent_confidence=pathway.get("confidence"),
        attention_signal=plan.get("attention_signal"),
    )
    for action in plan.get("actions", []):
        log_agent_event(
            session_id=session_id,
            response_id=response_id,
            event_type="suggested",
            pathway_id=pathway.get("id"),
            pathway_title=pathway.get("title"),
            action_id=action.get("id"),
            action_kind=action.get("kind"),
            action_label=action.get("label"),
            intent_confidence=pathway.get("confidence"),
            attention_signal=plan.get("attention_signal"),
        )


def read_agent_events(limit: int | None = None) -> list[dict[str, str]]:
    try:
        ensure_event_file()
        with _EVENT_LOCK:
            with AGENT_EVENTS_FILE.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = [dict(row) for row in csv.DictReader(handle)]
    except OSError:
        return []
    return rows[-limit:] if limit else rows


def _rank(rows: list[dict[str, str]], field: str, event_type: str | None = None) -> list[dict[str, Any]]:
    counter: Counter[str] = Counter()
    for row in rows:
        if event_type and row.get("event_type") != event_type:
            continue
        value = _safe(row.get(field), 120)
        if value:
            counter[value] += 1
    return [{"label": label, "count": count} for label, count in counter.most_common(10)]


def build_agent_insights() -> dict[str, Any]:
    rows = read_agent_events()
    suggested = [row for row in rows if row.get("event_type") == "suggested"]
    clicked = [row for row in rows if row.get("event_type") == "clicked"]
    assessments = [row for row in rows if row.get("event_type") == "assessment"]

    guided_response_ids = {
        row.get("response_id") for row in suggested if row.get("response_id")
    }
    click_response_ids = {
        row.get("response_id") for row in clicked if row.get("response_id")
    }
    ctr = round((len(clicked) / len(suggested)) * 100, 1) if suggested else 0.0

    attention = [
        row for row in assessments if _safe(row.get("attention_signal"))
    ]
    handoff_clicks = sum(
        1 for row in clicked if row.get("action_kind") == "live_chat"
    )

    confidence_values: list[float] = []
    for row in assessments:
        try:
            if row.get("intent_confidence"):
                confidence_values.append(float(row["intent_confidence"]))
        except (TypeError, ValueError):
            pass

    avg_confidence = (
        round((sum(confidence_values) / len(confidence_values)) * 100, 1)
        if confidence_values else 0.0
    )

    return {
        "metrics": {
            "guided_responses": len(guided_response_ids),
            "suggestions_shown": len(suggested),
            "actions_clicked": len(clicked),
            "action_ctr": ctr,
            "handoff_clicks": handoff_clicks,
            "attention_flags": len(attention),
            "average_intent_confidence": avg_confidence,
            "responses_with_action_click": len(click_response_ids),
        },
        "pathways": _rank(assessments, "pathway_title", "assessment"),
        "clicked_actions": _rank(clicked, "action_label", "clicked"),
        "attention_signals": _rank(attention, "attention_signal", "assessment"),
        "recent": list(reversed(rows[-80:])),
    }
