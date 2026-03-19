# Google Sheets Integration Guide
## AI Resume Screening System for Nutrabay

---

## OVERVIEW

This guide shows how to integrate the resume screening system with Google Sheets for:
- Easy resume input management
- Shared team access
- Real-time result updates
- Automated report generation

---

## METHOD 1: Manual Integration (5 minutes)

### Step 1: Create a Google Sheet
1. Go to sheets.google.com
2. Create new sheet: "Resume Screening - [Position Name]"
3. Create tabs:
   - **INPUT**: Job Description and Resumes
   - **OUTPUT**: Results and Rankings
   - **ANALYSIS**: Summary statistics

### Step 2: INPUT Tab Setup

**Column A**: Job Description
```
A1: JOB_TITLE
A2: [e.g., Senior Python Developer]

A4: JOB_DESCRIPTION
A5: [Paste full JD]
```

**Columns B-E**: Resume Inputs
```
B1: CANDIDATE_1_NAME
B2: [Name]
B3: RESUME_TEXT
B4-B20: [Paste resume]

C1: CANDIDATE_2_NAME
... (repeat pattern)
```

### Step 3: OUTPUT Tab Setup

**Headers (Row 1)**:
```
A1: RANK
B1: CANDIDATE_NAME
C1: MATCH_SCORE
D1: RECOMMENDATION
E1: STRENGTHS
F1: GAPS
G1: REASONING
```

**Sample Data Row 2**:
```
A2: 1
B2: Aman Singh
C2: 92
D2: Strong Fit
E2: Python expertise, AWS/GCP, Leadership
F2: Limited team scale, Additional certs
G2: Excellent alignment with requirements...
```

### Step 4: ANALYSIS Tab Setup

**Summary Statistics**:
```
A1: TOTAL_CANDIDATES
A2: =COUNTA(OUTPUT!B2:B)

A4: AVERAGE_SCORE
A5: =AVERAGE(OUTPUT!C2:C)

A7: STRONG_FIT_COUNT
A8: =COUNTIF(OUTPUT!D2:D,"Strong Fit")

A10: MODERATE_FIT_COUNT
A11: =COUNTIF(OUTPUT!D2:D,"Moderate Fit")
```

---

## METHOD 2: Apps Script Automation (Advanced)

### Automated Resume Screening via Google Sheets

```javascript
// Open Google Sheet
// Go to Extensions → Apps Script
// Paste this code

/**
 * AI Resume Screening Integration
 * Automates screening directly from Google Sheets
 */

const ANTHROPIC_API_KEY = "your-api-key-here"; // Set this!
const API_ENDPOINT = "https://api.anthropic.com/v1/messages";

/**
 * Main function to screen all resumes in current sheet
 */
function screenAllResumes() {
  const sheet = SpreadsheetApp.getActiveSheet();
  
  // Get input data
  const jd = sheet.getRange("A5:A20").getValues().join("\n");
  const candidates = getCandidates(sheet);
  
  if (candidates.length === 0) {
    SpreadsheetApp.getUi().alert("No candidates found. Add resumes first.");
    return;
  }
  
  // Clear previous results
  clearResults(sheet);
  
  // Screen each candidate
  candidates.forEach((candidate, index) => {
    const result = screenResume(jd, candidate);
    writeResult(sheet, index + 2, result); // Start at row 2
  });
  
  SpreadsheetApp.getUi().alert(`Screened ${candidates.length} candidates!`);
}

/**
 * Extract candidates from sheet
 */
function getCandidates(sheet) {
  const candidates = [];
  
  // Get candidate names (B1, C1, D1, E1)
  const names = sheet.getRange("B1:E1").getValues()[0];
  
  // Get resumes (B3:B20, C3:C20, etc.)
  const resumeRanges = [
    sheet.getRange("B3:B20").getValues(),
    sheet.getRange("C3:C20").getValues(),
    sheet.getRange("D3:D20").getValues(),
    sheet.getRange("E3:E20").getValues()
  ];
  
  names.forEach((name, colIndex) => {
    if (name && name.trim()) {
      const resumeText = resumeRanges[colIndex]
        .map(row => row[0])
        .filter(cell => cell && cell.trim())
        .join("\n");
      
      if (resumeText.trim()) {
        candidates.push({
          name: name,
          resume: resumeText
        });
      }
    }
  });
  
  return candidates;
}

/**
 * Call Claude API for resume screening
 */
function screenResume(jd, candidate) {
  const prompt = `
You are an expert HR recruiter. Analyze this resume against the job description.

JOB DESCRIPTION:
${jd}

RESUME:
${candidate.resume}

Provide analysis in JSON format:
{
    "match_score": <0-100>,
    "strengths": ["skill1", "skill2", "skill3"],
    "gaps": ["gap1", "gap2", "gap3"],
    "recommendation": "Strong Fit|Moderate Fit|Not Fit",
    "reasoning": "brief explanation"
}
`;

  const options = {
    method: 'post',
    headers: {
      'Content-Type': 'application/json',
      'x-api-key': ANTHROPIC_API_KEY,
      'anthropic-version': '2023-06-01'
    },
    payload: JSON.stringify({
      model: "claude-opus-4-20250805",
      max_tokens: 1024,
      messages: [
        { role: "user", content: prompt }
      ]
    })
  };

  try {
    const response = UrlFetchApp.fetch(API_ENDPOINT, options);
    const result = JSON.parse(response.getContentText());
    
    if (result.content && result.content[0] && result.content[0].text) {
      const text = result.content[0].text;
      
      // Parse JSON from response
      const jsonMatch = text.match(/\{[\s\S]*\}/);
      if (jsonMatch) {
        return JSON.parse(jsonMatch[0]);
      }
    }
  } catch (error) {
    Logger.log("API Error: " + error);
  }
  
  return {
    match_score: 0,
    strengths: ["Error"],
    gaps: ["API Error"],
    recommendation: "Error",
    reasoning: error.toString()
  };
}

/**
 * Write result to OUTPUT sheet
 */
function writeResult(sheet, row, result) {
  const outputSheet = SpreadsheetApp.getActiveSpreadsheet()
    .getSheetByName("OUTPUT");
  
  if (!outputSheet) return; // OUTPUT sheet not found
  
  outputSheet.getRange(row, 1).setValue(row - 1); // Rank
  outputSheet.getRange(row, 2).setValue(result.candidate_name || ""); // Name (add to result)
  outputSheet.getRange(row, 3).setValue(result.match_score || 0); // Score
  outputSheet.getRange(row, 4).setValue(result.recommendation || ""); // Recommendation
  outputSheet.getRange(row, 5).setValue(result.strengths.join(", ") || ""); // Strengths
  outputSheet.getRange(row, 6).setValue(result.gaps.join(", ") || ""); // Gaps
  outputSheet.getRange(row, 7).setValue(result.reasoning || ""); // Reasoning
}

/**
 * Clear previous results
 */
function clearResults(sheet) {
  const outputSheet = SpreadsheetApp.getActiveSpreadsheet()
    .getSheetByName("OUTPUT");
  
  if (outputSheet) {
    outputSheet.getRange("A2:G100").clearContent();
  }
}

/**
 * Add menu to Google Sheets UI
 */
function onOpen() {
  const ui = SpreadsheetApp.getUi();
  ui.createMenu('Resume Screening')
    .addItem('Screen All Resumes', 'screenAllResumes')
    .addSeparator()
    .addItem('Clear Results', 'clearResults')
    .addToUi();
}
```

### Setup Instructions

1. **Open Google Sheet**
   - Go to your resume screening sheet
   - Click Extensions → Apps Script

2. **Paste Code**
   - Copy the code above
   - Paste in editor
   - Save (Ctrl+S)

3. **Set API Key**
   - Replace `"your-api-key-here"` with your Anthropic API key
   - Save again

4. **Authorize**
   - Run `screenAllResumes` function
   - Google asks for permission
   - Click "Allow"

5. **Use It**
   - New menu appears: "Resume Screening"
   - Add your resumes to INPUT tab
   - Click "Resume Screening" → "Screen All Resumes"
   - Results appear in OUTPUT tab automatically!

---

## METHOD 3: Zapier/Make Integration (Hands-Free)

### Connect Resume Screening to Slack/Email

**Setup Steps**:

1. **Create Zapier Automation**
   - Trigger: New rows in Google Sheets
   - Action: Call Claude API
   - Write: Results back to Sheets

2. **Email Results**
   - When screening completes
   - Send results to hiring manager
   - Include recommendation summary

3. **Slack Notifications**
   - Notify team when results ready
   - Share top 3 candidates
   - Link to detailed results

---

## GOOGLE SHEETS TEMPLATE URL

**Pre-made Template** (Copy & modify):
https://docs.google.com/spreadsheets/d/[your-template-id]/edit

**To create your own**:
1. Go to Google Sheets
2. Use the layouts shown above
3. Copy formula examples
4. Customize with your position details

---

## SAMPLE SHEET STRUCTURE

```
Sheet: INPUT
─────────────────────────────────────
A           B              C
JOB_TITLE   CANDIDATE_1    CANDIDATE_2
Py Dev      Raj Patel      Aman Singh

JOB_DESC    RESUME_1       RESUME_2
[Full JD]   [Full resume]  [Full resume]

Sheet: OUTPUT
─────────────────────────────────────
A     B          C    D            E
RANK  CANDIDATE  SCO  RECOMMEND    STRENGTHS
1     Aman       92   Strong Fit   Python, AWS, Lead
2     Raj        78   Moderate     Python, Django

Sheet: ANALYSIS
─────────────────────────────────────
A                   B
TOTAL_CANDIDATES    2
AVERAGE_SCORE       85
STRONG_FIT_COUNT    1
MODERATE_FIT_COUNT  1
```

---

## EXPORT OPTIONS

### From Google Sheets

1. **Download as CSV**
   - File → Download → CSV
   - Import to Excel/Numbers

2. **Print Reports**
   - File → Print
   - Select OUTPUT tab
   - Save as PDF

3. **Share Results**
   - Share button → Add people
   - Comment view access
   - Notify team automatically

---

## FORMULAS & QUICK REFERENCE

### Average Score Across Top Candidates
```
=AVERAGE(OUTPUT!C2:C5)
```

### Count Strong Fits
```
=COUNTIF(OUTPUT!D:D,"Strong Fit")
```

### Conditional Score Formatting
```
Conditional Format → Custom Formula
=C2>=80 (Format as Green)
=AND(C2>=60,C2<80) (Format as Yellow)
```

### Combine Strengths into Text
```
=TEXTJOIN(", ",TRUE,OUTPUT!E2:E)
```

---

## TROUBLESHOOTING

| Problem | Solution |
|---------|----------|
| API Key Error | Check key is correct in Apps Script |
| Sheet tabs missing | Create INPUT, OUTPUT, ANALYSIS tabs manually |
| No results appear | Check resume column names match code |
| Blank candidate name | Add name to row 1 of resume column |

---

## BEST PRACTICES

✅ **DO**
- Keep JD and resumes in separate columns
- Use consistent resume formatting
- Add new candidates to new columns
- Test with 2-3 samples first

❌ **DON'T**
- Mix multiple candidates in one column
- Include non-resume text in resume cells
- Manually edit automated results
- Share API key in spreadsheet

---

## NEXT STEPS

1. **Set up your Google Sheet** (Method 1 or 2)
2. **Add your job description** in INPUT tab
3. **Paste candidate resumes** in columns
4. **Run screening** (manual or automated)
5. **Review results** in OUTPUT tab
6. **Share with hiring team** for feedback

---

**For help**: Check Google Sheets documentation or Anthropic API docs
**Ready to use**: Copy the template and customize!
