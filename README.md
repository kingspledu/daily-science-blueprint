# TEXTBOOK BLUEPRINT — Evan-Moor Daily Science Series (Grades 1–3)

**AI 교재 역설계 및 동일 판본 재현을 위한 통합 시리즈 레퍼런스 시스템**  
Evan-Moor *Daily Science* 시리즈 3권 총 **488페이지** (16,312개 구조화 텍스트 블록)를 전수 추출·OCR 정규화·메타구조화하여, 원본 PDF 없이도 동일한 판본 규격의 신규 과학 교재를 생성·검증할 수 있도록 구축한 공개 아카이브입니다.

- **라이브 멀티북 웹사이트 (GitHub Pages)**: https://kingspledu.github.io/daily-science-blueprint/
- **시리즈 카탈로그**: [books/catalog.json](books/catalog.json)

| 교재 | 판본 / 코드 | 페이지 | 단원 | 데이터 루트 |
|---|---|---:|---|---|
| **Daily Science, Grade 1** | Teacher's Edition (`EMC 5011`) | 196 pp. | 6 Big Ideas (30 Weeks) | `data/` · `assets/original_pages/` |
| **Daily Science, Grade 2** | Student Practice Book (`EMC 6872`) | 146 pp. | 6 Big Ideas (30 Weeks) | `books/grade-2/data/` · `books/grade-2/assets/original_pages/` |
| **Daily Science, Grade 3** | Student Practice Book (`EMC 6873`) | 146 pp. | 6 Big Ideas (30 Weeks) | `books/grade-3/data/` · `books/grade-3/assets/original_pages/` |

---

## 실행 방법

```powershell
cd C:\Users\고보민\.gemini\antigravity\scratch\daily-science-blueprint
python -m http.server 8092
```

브라우저에서 `http://localhost:8092` 를 열면 13개 메뉴와 Grade 1–3 스위처가 포함된 AI 레퍼런스 웹사이트를 바로 사용할 수 있습니다.
