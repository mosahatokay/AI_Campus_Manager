# CampusAI — נספח שימוש ב־AI לאבן דרך א׳

**מגישים:** מוסא חאתוקי ונוריאן זועבי · **תקופת העבודה:** אוקטובר–נובמבר 2026 · **תאריך עדכון:** 29.11.2026

## כלי/מודל ותאריך, מטרה והנחיות מרכזיות

**ChatGPT של OpenAI** (בשיחה הנוכחית GPT-6; גרסאות מדויקות של שיחות מוקדמות לא אומתו) סייע בתכנון, כתיבת קוד Python וחוזי JSON Schema, בניית בדיקות, חיבור Mock/SQL Server, ניסוח מסמכים והסברים להרצות GitHub ו־Colab. הסיוע היה לאורך אוקטובר–נובמבר 2026. ההנחיות העיקריות: לפתח סוכן למזכירה לניהול חדרים ומבחנים; לאכוף ימי א׳–ה׳ 08:00–22:00, קיבולת/מחשבים/מקרן ואישור אנושי לפני שינוי; לשמר SQL Server מקומי אך לאפשר בדיקות מלאות ב־Mock וב־Colab ללא API בתשלום; לדווח על תוצאות אמיתיות בלבד; להפריד בין מודל מדומה למודל אמיתי.

**Qwen/Qwen2.5-0.5B-Instruct**, מודל שפה פתוח שנבדק ב־Google Colab על CPU ב־23–24.11.2026: בחר כלי `find_rooms` שהוחזר ממנו `ok`, אך בהמשך הפיק `12` במקום אובייקט JSON והתרחשה שגיאת `ValueError`/`model_unavailable`. **אין להציג זאת כהדגמת שיחה מלאה מוצלחת.** לא נדרש מודל בתשלום במסגרת בדיקות אבן דרך א׳.

## חלקים ששולבו ותיקונים שבוצעו

| רכיב | סוג הסיוע ב־AI | אימות שבוצע בפועל |
|---|---|---|
| שש פעולות `CampusTools`, חוזי JSON ושני backends | בניית קוד, ולידציה, הרשאות, מניעת התנגשויות | 135 בדיקות מקומיות ו־135 בדיקות ב־Colab נקי עברו (29.11.2026); בדיקות משתמש ליצירה/ביטול/שינוי ושליפת מבחנים ב־SQL Server מקומי |
| `CampusAgent` ומודלי ההחלטה | לולאה, מצב פר־שיחה, שמירה על אישור משתמש | דמו `ScriptedModel` מקומי וב־Colab, בלי קריאות API; כתיבה רק אחרי אישור |
| `src/context_comparison.py` | תכנון ניסוי מלא מול מצומצם | הרצה מקומית: 22 מול 8 הודעות, 3,153 מול 1,960 תווים; שם האירוע חסר במצומצם |
| `src/trace_examples.py` ו־`docs/traces/` | תיעוד לולאה תקינה וכשל זמני | הרצה מקומית: 1 מול 3 ניסיונות, ללא שינוי נתונים |
| `docs/milestone1.md`, נספח זה ו־README | ניסוח ותיקוני תיעוד בהתאם לקוד | כוללים שמות מלאים וחלוקת תרומה כפי שדווחה על ידי המגישים |

בוצעו תיקוני קוד בעקבות בדיקות חוזרות, הפרדת אישור פעולה מהחלטת המודל, שימור חמש הפעולות הקודמות והשלמת `list_exams` שנמצא בהצעת הפרויקט המאושרת. נבדקו כשל זמני, נתוני קלט שגויים ומניעת כתיבה לא מאושרת. נרשמו פערים מההצעה (שמות כלים, מספר ניסיונות ותקציב צעדים) במסמך התיעוד.

## גבולות ההוכחה ואחריות

ההרצות האוטומטיות להגשה משתמשות ב־`ScriptedModel` וב־`MockBackend`: ההחלטות נקבעות מראש והנתונים סינתטיים. הן מוכיחות תקינות לולאה, אישור, מצב, כלים ותגובה לכשל — **לא** איכות הבנת שפה חופשית של מודל אמיתי. בוצעו `135 passed in 2.48s` מקומית ו־`135 passed in 2.23s` ב־Colab נקי (29.11.2026); קיים צילום מסך של תוצאת Colab. לפי דיווח המגיש כל יתר תאי החובה הסתיימו בסימון ירוק. אין לייחס להדגמה הבנת שפה טבעית של LLM. אין סודות API בקבצי ההגשה. האחריות להבין, לבדוק ולאמת את קוד ה־AI היא של שני המגישים. תרומות שני המגישים מתועדות בטבלה ב־`docs/milestone1.md` בהתאם למשימות שבוצעו, לרבות עבודה משותפת על מחשב אחד.


---

# נספח שימוש ב-AI — אבן דרך ב׳

**תאריך עדכון:** 14.12.2026

## כלי הבינה המלאכותית

ChatGPT של OpenAI שימש ככלי עזר בתכנון,
כתיבת קוד, איתור תקלות, בניית בדיקות
והכנת התיעוד של אבן דרך ב׳.

## השימוש שבוצע

- המרת לולאת הסוכן ל-LangGraph.
- הגדרת State, Nodes, Edges ו-Reducers.
- מימוש Checkpointer וניהול שיחות.
- מימוש אישור אנושי באמצעות interrupt.
- בניית ממשק CampusGraphAgent.
- כתיבת 13 בדיקות אוטומטיות חדשות.
- תיקון מנגנון ההתאוששות משגיאות.
- הפקת תרשים הגרף ועקבות ביצוע.
- הכנת מסמכי התיעוד והוראות ההרצה.

## אימות התוצרים

הקוד הוטמע והורץ בסביבת הפיתוח המקומית
באמצעות VS Code ו-PowerShell.

בוצעו בדיקות חוזרות במהלך הפיתוח.

שתי בדיקות התאוששות משגיאות נכשלו
לפני תיקון הקוד ועברו לאחר התיקון.

תוצאות הבדיקות הסופיות:

- 135 בדיקות מקוריות.
- 13 בדיקות חדשות.
- 148 בדיקות מוצלחות.
- אפס כישלונות.

נבדקו גם שלושה תרחישים עם עקבות ביצוע:
נתונים קיימים, מידע חסר וכשל זמני.

## מגבלות ואחריות

ההרצות המאומתות בוצעו באמצעות ScriptedModel
ו-MockBackend ולא באמצעות מודל שפה אמיתי.

The real LLM experiment achieved partial success.
SQL Server integration remains unverified.

ChatGPT שימש ככלי עזר לפיתוח.
האחריות להבנת הקוד ולתקינותו
נשארת בידי המגישים.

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


## Milestone 2 - Final development update

AI assistant: ChatGPT (OpenAI GPT-6.2).
Date: 14.12.2026.

Instructions:
Implement the four required paths, clarification
interrupt/resume, bounded execution and session isolation.

Additional work:
- Clarification nodes and interface.
- Four new automated tests.
- Graph state updates using stream.
- Five execution trace files.
- Progress report and updated graph diagram.

Latest local result: 152 passed.
Colab verification completed on 28.12.2026: 152 passed in 4.72s.
Visual LangGraph diagram rendered and saved.
The earlier 148-test result remains historical evidence.



## API and cost limitation

No paid API key was purchased or configured.
All required tests use ScriptedModel and MockBackend
without API costs.

The optional real-model experiment uses free Qwen
weights through Hugging Face.

Paid API integration and Colab Secrets integration
are not implemented in this submission.
