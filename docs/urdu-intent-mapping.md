# Urdu Intent-to-Action Mapping - Phase 5

**Feature**: Bilingual Chatbot (User Story 6)
**Languages**: English (en) + Urdu (ur)
**Implementation**: `backend/src/ai/urdu.py`

---

## Language Detection

### Script Detection Logic

| Script | Unicode Range | Detection |
|--------|---------------|-----------|
| Arabic/Urdu | U+0600 - U+06FF | `is_urdu_char()` |
| English/Latin | ASCII A-Z, a-z | `is_english_char()` |

### Detection Thresholds

| Urdu Ratio | English Ratio | Result |
|------------|---------------|--------|
| > 70% | - | `Language.URDU` |
| - | > 70% | `Language.ENGLISH` |
| > 30% | < urdu | `Language.URDU` |
| < 30% | < 30% | `Language.MIXED` |

---

## Intent-to-Action Mapping Table

### ADD Task (CommandAction.ADD)

| Urdu Keyword | Transliteration | English Equivalent |
|--------------|-----------------|-------------------|
| نیا کام | naya kaam | new task |
| کام شامل | kaam shamil | add task |
| شامل کرو | shamil karo | add (it) |
| بناؤ | banao | create |
| نیا | naya | new |
| شامل | shamil | add |
| ڈالو | dalo | put/add |
| لکھو | likho | write |

**Example Commands**:
```
نیا کام شامل کرو: دودھ خریدنا
→ ADD task "دودھ خریدنا"

کام بناؤ: میٹنگ کی تیاری
→ ADD task "میٹنگ کی تیاری"
```

---

### LIST Tasks (CommandAction.LIST)

| Urdu Keyword | Transliteration | English Equivalent |
|--------------|-----------------|-------------------|
| دکھاؤ | dikhao | show |
| میرے کام | mere kaam | my tasks |
| کام دکھاؤ | kaam dikhao | show tasks |
| فہرست | fehrist | list |
| سب کام | sab kaam | all tasks |
| کیا کرنا ہے | kya karna hai | what to do |
| باقی کام | baqi kaam | remaining tasks |

**Example Commands**:
```
میرے کام دکھاؤ
→ LIST all tasks

باقی کام کیا ہیں؟
→ LIST pending tasks
```

---

### COMPLETE Task (CommandAction.COMPLETE)

| Urdu Keyword | Transliteration | English Equivalent |
|--------------|-----------------|-------------------|
| مکمل | mukammal | complete |
| ہو گیا | ho gaya | done |
| ختم | khatam | finished |
| کر لیا | kar liya | did it |
| پورا | poora | full/complete |
| ہو گئی | ho gayi | done (feminine) |

**Example Commands**:
```
پہلا کام مکمل کرو
→ COMPLETE task 1

کام ہو گیا
→ COMPLETE (contextual task)
```

---

### DELETE Task (CommandAction.DELETE)

| Urdu Keyword | Transliteration | English Equivalent |
|--------------|-----------------|-------------------|
| حذف | hazf | delete |
| مٹا دو | mita do | erase |
| ہٹاؤ | hatao | remove |
| نکالو | nikalo | take out |
| ختم کرو | khatam karo | end it |
| مٹاؤ | mitao | erase |

**Example Commands**:
```
دوسرا کام حذف کرو
→ DELETE task 2

یہ کام مٹا دو
→ DELETE (contextual task)
```

---

### UPDATE Task (CommandAction.UPDATE)

| Urdu Keyword | Transliteration | English Equivalent |
|--------------|-----------------|-------------------|
| تبدیل | tabdeel | change |
| بدلو | badlo | change (imperative) |
| ترمیم | tarmeem | edit |
| اپڈیٹ | update | update (loan word) |
| درست | durust | correct |
| ٹھیک کرو | theek karo | fix it |

**Example Commands**:
```
پہلے کام کا عنوان بدلو
→ UPDATE task 1 title

کام میں ترمیم کرو
→ UPDATE (contextual task)
```

---

## Priority Mapping

| Urdu Keyword | Transliteration | Priority Level |
|--------------|-----------------|----------------|
| اہم | aham | 1 (Critical) |
| ضروری | zaroori | 1 (Critical) |
| فوری | fori | 1 (Critical) |
| اعلی | aala | 2 (High) |
| زیادہ | zyada | 2 (High) |
| درمیانی | darmiyani | 3 (Medium) |
| کم | kam | 4 (Low) |
| عام | aam | 5 (None) |

**Example Commands**:
```
فوری کام بناؤ: رپورٹ جمع کروانا
→ ADD task "رپورٹ جمع کروانا" with priority=1 (Critical)

اہم کام شامل کرو
→ ADD task with priority=1 (Critical)
```

---

## Time Expressions

| Urdu Keyword | Transliteration | English Equivalent |
|--------------|-----------------|-------------------|
| آج | aaj | today |
| کل | kal | tomorrow |
| اگلے ہفتے | agle hafte | next week |
| اگلے مہینے | agle mahine | next month |
| ابھی | abhi | now |
| جلدی | jaldi | soon |
| فوری | fori | immediately |

**Example Commands**:
```
کل تک کام بناؤ: خریداری
→ ADD task "خریداری" due tomorrow

آج کے کام دکھاؤ
→ LIST tasks due today
```

---

## Response Templates

### Success Responses (Urdu)

| Key | Template | Variables |
|-----|----------|-----------|
| task_created | کام شامل ہو گیا: {title} | title |
| task_completed | کام مکمل ہو گیا: {title} | title |
| task_deleted | کام حذف ہو گیا | - |
| task_updated | کام اپڈیٹ ہو گیا: {title} | title |
| tasks_list_header | آپ کے کام ({count}): | count |
| no_tasks | کوئی کام نہیں ہے | - |
| recurring_next | اگلا کام بن گیا: {date} | date |
| priority_set | ترجیح سیٹ ہو گئی: {level} | level |
| tags_added | ٹیگز شامل ہو گئے: {tags} | tags |

### Error Responses (Urdu)

| Key | Template | Variables |
|-----|----------|-----------|
| task_not_found | کام نہیں ملا | - |
| confirmation_needed | کیا آپ واقعی '{action}' کرنا چاہتے ہیں؟ | action |
| clarification_needed | براہ کرم وضاحت کریں: {question} | question |
| error_occurred | معذرت، کچھ غلط ہو گیا | - |

---

## RTL Text Rendering

### CSS Configuration

```css
/* frontend/src/app/globals.css */
[dir="rtl"] {
  text-align: right;
  direction: rtl;
}

.urdu-text {
  font-family: 'Noto Nastaliq Urdu', serif;
  line-height: 2;
}
```

### React Component Logic

```tsx
// frontend/src/components/chat/MessageBubble.tsx
const isUrdu = (text: string) => {
  const urduRegex = /[\u0600-\u06FF]/;
  return urduRegex.test(text);
};

<div dir={isUrdu(message.content) ? 'rtl' : 'ltr'}>
  {message.content}
</div>
```

---

## API Integration

### Chat Endpoint

```
POST /api/chat/message
Content-Type: application/json

{
  "conversation_id": "uuid",
  "message": "نیا کام شامل کرو: دودھ خریدنا"
}

Response:
{
  "id": "uuid",
  "role": "assistant",
  "content": "کام شامل ہو گیا: دودھ خریدنا",
  "language": "ur",
  "generated_command": "bonsai add --title \"دودھ خریدنا\"",
  "confidence_score": 0.95
}
```

### Language Detection Flow

```
User Input → detect_language() → LanguageDetectionResult
                                        │
                    ┌───────────────────┼───────────────────┐
                    │                   │                   │
                    ▼                   ▼                   ▼
              Language.URDU      Language.ENGLISH    Language.MIXED
                    │                   │                   │
                    ▼                   ▼                   ▼
            match_urdu_command()  AI Interpreter     Dominant language
                    │                   │                   │
                    ▼                   ▼                   ▼
              CommandAction      InterpretedCommand   Fallback to AI
```

---

## Test Coverage

### Unit Tests (`backend/tests/unit/test_urdu_nlp.py`)

| Test Class | Coverage |
|------------|----------|
| TestLanguageDetection | Urdu script, Roman Urdu, English, Mixed |
| TestUrduPatterns | ADD, LIST, COMPLETE, DELETE patterns |
| TestUrduResponses | Success, error, Roman Urdu responses |
| TestScriptDetection | Arabic range, text ratio |

### Integration Tests (`backend/tests/integration/test_urdu_chat.py`)

| Test Class | Coverage |
|------------|----------|
| TestUrduTaskCreation | Create via Urdu, Roman Urdu |
| TestUrduLanguageResponse | Response language matching |
| TestUrduChatHistory | Message storage, RTL handling |

---

## Implementation Files

| File | Purpose |
|------|---------|
| `backend/src/ai/urdu.py` | Language detection, patterns, responses |
| `backend/src/ai/interpreter.py` | Urdu pattern matching before AI |
| `backend/src/api/chat.py` | Language field in response |
| `frontend/src/components/chat/ChatWindow.tsx` | RTL rendering |
| `frontend/src/components/chat/MessageBubble.tsx` | Direction detection |
| `frontend/src/app/layout.tsx` | Noto Nastaliq Urdu font |

---

**Version**: 1.0.0
**Last Updated**: 2026-01-30
