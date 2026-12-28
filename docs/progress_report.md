# CampusAI — דוח התקדמות אבן דרך ב׳

**מגישים:** מוסא חאתוקי ונוריאן זועבי

**תאריך:** 14.12.2026

## התקדמות ביחס למפרט

הושלם מימוש ששת כלי הסוכן לניהול חדרים
ומבחנים, כולל חוזים, ולידציה והרשאות.

לולאת הסוכן הומרה ל-LangGraph עם State,
Reducers, Nodes, Conditional Edges,
Checkpointer ותקציב של שישה צעדי מודל.

הושלמו ארבעת מסלולי החובה:
הצלחה, מידע חסר, כשל זמני ומיצוי תקציב צעדים.

נוספו עצירה וחידוש לצורך קבלת מידע חסר
ואישור אנושי לפעולות כתיבה.

## מצב הכלים

| כלי | מצב | אישור אנושי |
|---|---|---|
| find_rooms | ממומש ונבדק ב-Mock | לא |
| get_availability | ממומש ונבדק ב-Mock | לא |
| list_exams | ממומש ונבדק ב-Mock | לא |
| create_reservation | ממומש ונבדק ב-Mock | כן |
| cancel_reservation | ממומש ונבדק ב-Mock | כן |
| update_reservation | ממומש ונבדק ב-Mock | כן |

כל ששת הכלים זמינים בגרף.
מסד הנתונים בהדגמת Colab הוא סינתטי.

## מדדי הצלחה מעודכנים

- 152 מתוך 152 בדיקות מקומיות עברו.
- ארבעה מתוך ארבעה מסלולי חובה נבדקו.
- הופקו חמישה קובצי עקבות.
- עצירה וחידוש באותו thread_id.
- הפרדת מצב בין שתי שיחות.
- מניעת כתיבה ללא אישור.
- עצירה לאחר מיצוי תקציב הצעדים.

## תוכנית המשך לשיעורים 6–9

- בחינת RAG עבור נהלים ומידע מנהלי.
- הערכת איכות החלטות ותשובות המודל.
- הרחבת בדיקות עם מודל שפה אמיתי.
- אימות חיבור הגרף ל-SQL Server.
- הכנת ממשק משתמש ופריסה.
- בחינת ריבוי סוכנים רק אם קיימת הצדקה.

כרגע סוכן יחיד מתאים להיקף הפרויקט,
ולכן אין הצדקה להוסיף סוכנים נוספים.

## סיכונים ומגבלות

- מודל Qwen קטן עלול להחזיר JSON לא תקין.
- הזיכרון אינו נשמר לאחר סגירת התהליך.
- חיבור הגרף החדש ל-SQL טרם אומת.
- אישורים מקבילים טרם נבדקו.
- Live graph rendering requires internet access.

## משוב מאבן דרך א׳

באבן דרך א׳ התקבל ציון 100 ללא הערות
או דרישות תיקון נוספות מצד המרצה.

באבן דרך ב׳ הורחב המימוש בהתאם לדרישות
המטלה החדשה, תוך שמירה על המימוש המקורי
ועל תקינות הבדיקות הקיימות.

## חלוקת תרומה

| מגיש | תרומה באבן דרך ב׳ |
|---|---|
| מוסא חאתוקי | פיתוח ובדיקת המימוש בשיתוף נוריאן |
| נוריאן זועבי | פיתוח ובדיקת המימוש בשיתוף מוסא |

העבודה התבצעה במשותף על מחשב פיתוח אחד.
ניהול המאגר והעלאת הקוד בוצעו באמצעות
חשבון GitHub אחד.

הפיתוח נעשה בסיוע ChatGPT.
השימוש בכלי מתועד ב-ai_usage.md.

## API and cost limitation

No paid API key was purchased or configured.
All required tests use ScriptedModel and MockBackend
without API costs.

The optional real-model experiment uses free Qwen
weights through Hugging Face.

Paid API integration and Colab Secrets integration
are not implemented in this submission.


## Verification update - 28.12.2026

- Google Colab: 152 passed in 4.72s.
- Visual LangGraph diagram verified and saved.
- Execution trace summaries reduced to 2,180 characters.
- Saved notebook outputs available as backup.
