# CampusAI - Milestone 2 (LangGraph)

[Open Milestone 2 in Google Colab](https://colab.research.google.com/github/mosahatokay/AI_Campus_Manager/blob/ab0d603d46c857ff82fd9dc481340d04ef7c155d/CampusAI_langgraph_demo.ipynb)

## Implementation

- StateGraph with nodes and conditional edges.
- TypedDict state and reducers.
- Human approval using interrupt and Command.
- Missing information interrupt and resume.
- In-memory checkpointing and session isolation.
- Validation error recovery.
- Six-step default execution limit.

## Test results

- Milestone 1: 135 passed.
- Milestone 2: 17 passed.
- Total: 152 passed.
- Failures: 0.

## Run locally

    python -m pip install -r requirements.txt
    python -m pytest -q
    python -m src.demo_graph_agent
    python -m src.graph_trace_examples

## Documentation

- [Milestone 2 Report](docs/milestone2.md)
- [Progress Report](docs/progress_report.md)
- [AI Usage](docs/ai_usage.md)
- [Step Limit Trace](docs/traces/milestone2_step_limit.json)
- [Checkpoint Isolation](docs/traces/milestone2_checkpoint_isolation.json)
- [LangGraph Diagram](docs/agent_graph.mmd)
- [Success Trace](docs/traces/milestone2_success.json)
- [Missing Information Trace](docs/traces/milestone2_missing_information.json)
- [Transient Failure Trace](docs/traces/milestone2_transient_failure.json)

## Limitations

Tests use ScriptedModel and MockBackend.
The real LLM experiment achieved partial success.
SQL Server integration has not yet been verified.
Checkpoint persistence is in-memory only.

---

# Milestone 1 - Original documentation

# CampusAI — סוכן מזכירות לניהול חדרים ומבחנים

**קורס:** סוכני AI · **אבן דרך א׳** · **מגישים:** מוסא חאתוקי ונוריאן זועבי

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mosahatokay/AI_Campus_Manager/blob/main/CampusAI_agent_demo.ipynb)

**[פתיחת מחברת ההגשה ב־Google Colab](https://colab.research.google.com/github/mosahatokay/AI_Campus_Manager/blob/main/CampusAI_agent_demo.ipynb)**

## מה הפרויקט עושה?

סוכן למזכירה הראשית במכללה: מאתר חדרים לפי קיבולת וציוד, בודק שעות פנויות, מציג מבחנים מתוכננים ומציע יצירה, ביטול או עדכון של הזמנה. פעולות כתיבה דורשות אישור מפורש מטעם יישום מהימן. הכלים אוכפים ימים א׳–ה׳, שעות 08:00–22:00, בדיקת תפוסה וציוד. חיפוש ללא שעות מציג חלונות זמינים.

בתצורת ההגשה, כל החדרים וההזמנות הם **נתונים סינתטיים** ב־`MockBackend`: חמישה בניינים × שלוש קומות × שמונה חדרים = 120 חדרים. אין תלות במודל API בתשלום, בחיבור SQL Server או ב־GPU.

## הרצה ב־Google Colab — חובה בהגשה

1. פתחו את [CampusAI_agent_demo.ipynb](https://colab.research.google.com/github/mosahatokay/AI_Campus_Manager/blob/main/CampusAI_agent_demo.ipynb).
2. בחרו **Runtime → Run all** במחברת חדשה (CPU רגיל מספיק). תאי החובה מורידים את המאגר באמצעות `git clone` ומתקינים את `requirements.txt` עם גרסאות נעולות.
3. בדקו שהפלט מציג את `pytest` (בהרצה המקומית וב־Colab נקי ביום 29.11.2026 אומתו **135 passed**), את דמו לולאת הסוכן, את השוואת ההקשר ואת שני קובצי העקבות. תעדו צילומי מסך של הרצות שבוצעו באמת.
4. התא האופציונלי עם `RUN_FREE_MODEL = False` **כבוי כברירת מחדל**. אין צורך להפעילו בשביל אבן דרך א׳; `ScriptedModel` הוא מודל **מדומה**, לא LLM.

**ההגשה כוללת קישור למאגר ואת מזהה ה־commit הסופי.** קוד ההרצה כבר נבדק ב־Colab נקי ב־29.11.2026; לאחר עדכון מסמכי התרומה נרשום בהגשה את מזהה ה־commit העדכני.

## הרצה מקומית

מ־root המאגר (Python 3.10+ מומלץ):

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.demo_agent
python -m src.demo_exams
python -m src.context_comparison
python -m src.trace_examples
```

`src.context_comparison` כותב `docs/context_comparison_results.json`. `src.trace_examples` כותב `docs/traces/success.json` ו־`docs/traces/transient_failure.json`.

## כלים, חוזים והרשאות

| כלי | תפקיד | אישור |
|---|---|---|
| `find_rooms` | חיפוש חדרים לפי נתונים וזמינות | לא |
| `get_availability` | חלונות זמן פנויים | לא |
| `list_exams` | רשימת מבחנים לפי תאריך ומסננים | לא |
| `create_reservation` | יצירת הזמנה | כן |
| `cancel_reservation` | ביטול הזמנה | כן |
| `update_reservation` | שינוי הזמנה | כן |

חוזי JSON Schema נמצאים בקובצי `*_contract.json` שבשורש המאגר וכן `tool_contract.json` ו־`availability_contract.json`. `src/tools.py` מאמת את הקלט, מפריד בין שגיאות, מגביל ניסיונות חוזרים בקריאה (ניסיון ראשון + עד שני retries) ואינו מבצע ניסיונות כתיבה חוזרים אחרי תוצאה לא ודאית. `SQLServerBackend` מגדיר timeout חיבור ו־statement של 5 שניות ב־ODBC; ה־Mock פועל מקומית בלי רשת. `src/agent.py` מגדיר מצב שיחה נפרד לפי מזהה, תיעוד והצעה לפני אישור. במצב Mock החלטות הכלים מוכנות מראש על ידי `ScriptedModel` — לא בדיקה של הבנת שפה טבעית.

## מימוש SQL Server — מקומי בלבד (לא נדרש ב־Colab)

`src/sql_backend.py` מאפשר עבודה מול טבלאות `CampusAI` קיימות באמצעות Windows Authentication. במחשב עם SQL Server ו־ODBC Driver 17/18 יש להתקין `pyodbc` בנפרד ולהגדיר `CAMPUS_SQL_SERVER`. אין סיסמאות בקוד. בדיקות ה־Mock אינן נוגעות במסד הנתונים. בדיקות קריאה וכתיבה בסיסיות בוצעו גם מול SQL Server מקומי, אבל אין תלות בו בשחזור ההגשה.

## תיעוד וראיות

- [תיעוד אבן דרך א׳](docs/milestone1.md) — ארכיטקטורה, מצב, השוואת הקשר, מגבלות, תרומת המגישים.
- [נספח שימוש ב־AI](docs/ai_usage.md) — במה נעזרנו ב־ChatGPT ומה אומת בפועל.
- [השוואת הקשר מלא/מצומצם](docs/context_comparison.md) ו־[תוצאות JSON](docs/context_comparison_results.json).
- [עקבות הצלחה](docs/traces/success.json) ו־[עקבות כשל זמני](docs/traces/transient_failure.json).
- [תיעוד עקבות](docs/traces/README.md).

**הערה אקדמית:** בשלב הזה הוכח בבדיקות תהליך Python מבוקר עם החלטות מדומות. ניסיון נפרד עם Qwen חינמי בחר כלי ראשון אך נכשל בשלב התשובה; הוא לא מוצג כהדגמת שפה חופשית מוצלחת. עבודת הצוות כללה עבודה במשותף על מחשב פיתוח אחד; חלוקת התרומה מפורטת ב־[מסמך אבן הדרך](docs/milestone1.md). אין לכלול מספרי תעודות זהות במאגר הציבורי.


## Real LLM Experiment - 14.12.2026

Model: Qwen/Qwen2.5-0.5B-Instruct
Environment: Google Colab CPU

Results:
- Model loading: successful.
- Independent tool selection: successful.
- Selected tool: find_rooms.
- Input validation: successful.
- Tool execution: successful.
- Tool attempts: 1.
- Tool latency: 1.58 ms.
- Memory update: successful.
- Second model step: ValueError.
- Final response: failed.
- Controlled error handling: successful.

Conclusion:
The real language model independently selected
and executed the correct tool through LangGraph.
However, the complete conversation did not finish.

The experiment achieved partial success.
The exact cause of ValueError was not verified.

All 148 local automated tests passed.


## API and cost limitation

No paid API key was purchased or configured.
All required tests use ScriptedModel and MockBackend
without API costs.

The optional real-model experiment uses free Qwen
weights through Hugging Face.

Paid API integration and Colab Secrets integration
are not implemented in this submission.
