# CampusAI — אבן דרך ב׳

**קורס:** סוכני AI

**מגישים:** מוסא חאתוקי ונוריאן זועבי

## 1. מטרת הפרויקט

CampusAI הוא סוכן AI המיועד למזכירה הראשית במכללה.
הסוכן מאפשר חיפוש חדרים, בדיקת זמינות, הצגת מבחנים,
יצירת הזמנות, ביטול הזמנות ועדכון הזמנות קיימות.

באבן דרך ב׳ הומרה לולאת הסוכן המקורית
לגרף המבוסס על LangGraph.

## 2. ארכיטקטורת המערכת

המימוש החדש נמצא בקבצים:

- src/agent_graph.py
- src/graph_agent.py
- src/demo_graph_agent.py
- src/graph_trace_examples.py

המימוש המקורי מאבן דרך א׳ נשמר ללא שינוי.

## 3. State וניהול זיכרון

מצב הסוכן מוגדר באמצעות TypedDict וכולל:

- מזהה שיחה.
- היסטוריית הודעות.
- זיכרון מובנה של תוצאות הכלים.
- היסטוריית החלטות.
- מספר צעדים ומגבלת צעדים.
- הפעולה שנבחרה על ידי המודל.
- מצב האישור האנושי.
- תוצאת הפעולה ומצב הריצה.

נעשה שימוש ב-Reducers מסוג operator.add
לצבירת הודעות, דיאלוג ותיעוד החלטות.

InMemorySaver משמש לשמירת מצב בין פניות
ולהפרדה בין שיחות באמצעות thread_id.

## 4. צמתים בגרף

| Node | תפקיד |
|---|---|
| initialize | אתחול סבב שיחה |
| decision | בחירת הפעולה באמצעות המודל |
| validate | אימות מול JSON Schema |
| tool | הפעלת כלי ללא הרשאת כתיבה |
| approval | עצירה לקבלת אישור אנושי |
| approved_write | ביצוע פעולת כתיבה מאושרת |
| observation | תיעוד תוצאת הכלי |
| memory | עדכון הזיכרון |
| final | החזרת תשובה למשתמש |
| rejected | טיפול בדחיית פעולה |
| error | טיפול בשגיאות |
| step_limit | עצירה במגבלת הצעדים |

תרשים הגרף שהופק ישירות מהמימוש:

[LangGraph Diagram](agent_graph.mmd)

## 5. קשתות ותהליך קבלת החלטות

הגרף משתמש בקשתות רגילות ובקשתות מותנות.

המודל בוחר את הכלי הבא או תשובה סופית
בהתאם לבקשת המשתמש ולמידע שהתקבל.

הקוד אחראי על ניתוב, ולידציה, הרשאות
ומגבלות בטיחות, ולא על בחירת הכלי העסקי.

לאחר הפעלת כלי קריאה, התוצאה נשמרת
בזיכרון ומועברת למודל לקבלת החלטה נוספת.

במקרה של פרמטרים לא תקינים, המודל מקבל
שגיאה ויכול לבחור פעולה מתקנת.

מספר צעדי המודל מוגבל לשישה כברירת מחדל.

## 6. אישור אנושי ובטיחות

פעולות יצירה, ביטול ועדכון הזמנות
דורשות אישור אנושי מפורש.

LangGraph interrupt עוצר את ההרצה
לפני ביצוע פעולת הכתיבה.

לאחר אישור באמצעות ממשק היישום,
ההרצה מתחדשת באמצעות Command(resume).

הודעת טקסט רגילה אינה נחשבת לאישור.

נבדקו אישור, דחייה, קלט אישור לא תקין
וניסיון אישור חוזר לאחר סיום הפעולה.

בהדגמה היו שש הזמנות לפני האישור
ושבע הזמנות לאחר ביצוע הזמנה מאושרת.

## 7. תרחישי בדיקה ועקבות ביצוע

### תרחיש 1 — נתונים קיימים

חיפוש חדר עבור 35 סטודנטים,
20 מחשבים ומקרן בתאריך מוגדר.

תוצאה: נמצאו חדרים מתאימים.

- צעדי מודל: 2
- ניסיונות הפעלת כלי: 1

[Trace](traces/milestone2_success.json)

### Scenario 2 - Missing information

The model requests missing information using ask_user.
The graph pauses using interrupt and saves its state.
The user provides the missing date.
Command(resume) continues the same thread.

- Model steps: 3
- Tool attempts before resume: 0
- Tool attempts after resume: 1
- Final result: success

[Trace](traces/milestone2_missing_information.json)

### תרחיש 3 — כשל זמני

מדומה כשל זמני בבדיקת זמינות חדר.

שכבת הכלים מבצעת ניסיון חוזר
ומחזירה תוצאה תקינה לגרף.

- צעדי מודל: 2
- ניסיונות הפעלת כלי: 2

[Trace](traces/milestone2_transient_failure.json)

### Scenario 4 - Step budget exhausted

- Model steps: 6
- Final status: step_limit
- Controlled termination: successful

[Trace](traces/milestone2_step_limit.json)

### Checkpointer and session isolation

Session A pauses, session B completes,
and session A resumes without losing its state.

[Evidence](traces/milestone2_checkpoint_isolation.json)

## 8. תוצאות בדיקות אוטומטיות

בהרצה המקומית התקבלו:

- 135 בדיקות מאבן דרך א׳.
- 17 בדיקות חדשות מאבן דרך ב׳.
- סך הכול: 152 בדיקות שעברו.
- מספר כישלונות: 0.

נבדקו גם שמירת זיכרון, הפרדת שיחות,
מגבלת צעדים והתאוששות משגיאות ולידציה.

## 9. הוראות הרצה

התקנת תלויות:

    python -m pip install -r requirements.txt

הרצת הבדיקות:

    python -m pytest -q

הדגמת הסוכן:

    python -m src.demo_graph_agent

הפקת עקבות:

    python -m src.graph_trace_examples

## 10. מגבלות המימוש

הבדיקות וההדגמות משתמשות ב-ScriptedModel
וב-MockBackend עם נתונים סינתטיים.

החלטות המודל בתרחישי הבדיקה מוכנות מראש,
ולכן הבדיקות אינן הוכחה להבנת שפה טבעית
באמצעות מודל שפה אמיתי.

הזיכרון נשמר במהלך חיי התהליך בלבד.

ממשק האישור נבדק בהרצות סדרתיות,
ולא בתרחישים של אישורים מקבילים.

The real LLM experiment achieved partial success.
SQL Server integration remains unverified.

## 11. סיכום

המערכת הומרה מלולאת Python לגרף LangGraph
מפורש הכולל State, Nodes, Edges,
זיכרון, אישור אנושי, מגבלת צעדים
ומנגנון התאוששות משגיאות.

המימוש המקורי נשמר, וכל 152 הבדיקות
עברו בהצלחה בסביבת הבדיקה המקומית.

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

---

## 12. השוואה למימוש משיעור 4

במימוש המקורי ניהול זרימת הסוכן התבצע
באמצעות לולאת Python ותנאים מפורשים.

במימוש החדש זרימת הבקרה מיוצגת באמצעות
StateGraph, צמתים וקשתות מותנות.

בחירת הפעולה העסקית נשארה באחריות המודל,
בעוד שהגרף אחראי על ניתוב ובקרת ביצוע.

### מה נעשה פשוט יותר?

- הפרדת אחריות בין רכיבי המערכת.
- הצגת מסלולי הריצה באמצעות תרשים.
- תיעוד שינויי מצב בכל צומת.
- עצירה וחידוש באמצעות Checkpointer.
- בדיקת מסלולים באופן עצמאי.

### מה דרש עבודה נוספת?

- התאמת מבנה המצב ל-LangGraph.
- הגדרת Reducers למניעת אובדן מידע.
- התאמת תקציב הצעדים למספר הצמתים.
- הפרדה בין אישור אנושי לבקשת הבהרה.
- שמירת תאימות למימוש המקורי.
- התאמת ממשק השיחה לעצירה וחידוש.

המימוש המקורי נשמר לצורך השוואה,
והבדיקות הקיימות ממשיכות לעבור בהצלחה.

## 13. Clarification nodes

- prepare_clarification: records the missing information question.
- clarification: pauses with interrupt and receives human input.
- decision: continues using the updated conversation.

Clarification does not authorize reservation writes.

## 14. Progress report

[Progress Report](progress_report.md)

## 15. Updated graph diagram

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	initialize(initialize)
	decision(decision)
	validate(validate)
	tool(tool)
	approval(approval)
	approved_write(approved_write)
	observation(observation)
	memory(memory)
	prepare_clarification(prepare_clarification)
	clarification(clarification)
	final(final)
	error(error)
	rejected(rejected)
	step_limit(step_limit)
	__end__([<p>__end__</p>]):::last
	__start__ --> initialize;
	approval -.-> approved_write;
	approval -.-> rejected;
	approved_write --> observation;
	clarification --> decision;
	decision -.-> error;
	decision -.-> final;
	decision -. &nbsp;clarify&nbsp; .-> prepare_clarification;
	decision -.-> step_limit;
	decision -. &nbsp;approval&nbsp; .-> validate;
	initialize --> decision;
	memory -. &nbsp;end&nbsp; .-> __end__;
	memory -.-> decision;
	memory -.-> step_limit;
	observation --> memory;
	prepare_clarification --> clarification;
	tool --> observation;
	validate -.-> approval;
	validate -.-> error;
	validate -.-> tool;
	error --> __end__;
	final --> __end__;
	rejected --> __end__;
	step_limit --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc

```


## API and cost limitation

No paid API key was purchased or configured.
All required tests use ScriptedModel and MockBackend
without API costs.

The optional real-model experiment uses free Qwen
weights through Hugging Face.

Paid API integration and Colab Secrets integration
are not implemented in this submission.
