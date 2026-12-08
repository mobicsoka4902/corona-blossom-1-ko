# Corona Blossom Vol.1 한패 작업 메모 (작업 중 갱신)

## 구조 요약
- 엔진 KiriKiri Z + CxDec 암호화. 파일별 키: 앞 구역 [0, L) XOR kh, 뒤 구역 XOR kb, L = 0x55E + (hash & 0x24A). 64KB 안에 특수 XOR 2곳(위치 모름) 있음.
- hash = 목록의 adlr 값(내용 Adler-32). 엔진은 내용과 대조 안 함 → 원래 hash 유지하고 바뀐 바이트만 원래 키로 재암호화 (scripts/scnbuild.py).
- 새 파일은 "깨끗한 기증 해시"(donors.json, 특수 XOR 없음)로 암호화. 0xcd7dd107(kh16 kb01), 0x2483d71e(01/01) 등 5개.
- 아카이브 이름 = md5(소문자 경로 UTF-16LE). patch3.xp3로 덮어씀 (KAG가 patch2, patch3… 자동 로드).
- 대사 scn = PSB v3. texts 항목 t[2] = [JP, EN, CN] 각 [이름, 본문(코드 포함), 백로그용 본문…]. 중국어 칸을 한국어로 교체.
- 글꼴: embfontlist.tjs의 "思源黑体B" → NanumGothic.ttf (Config.tjs cn 글꼴 이름이 思源黑体B).
- 시험 패치(a01_01만) 게임에서 정상 표시 확인 (2026-11-29 02:11).

## 번역 규칙
- 일본어 원문 기준, %D$vlN; 코드 개수 유지, 「」≪≫ 원작 형식 유지, 루비 [읽기,n] 제거.
- %f源ノ角ゴシックB;#00ff92cb;♥%fuser;#; 같은 하트 태그는 그대로 유지.
- 이름: tr/glossary.json. 시노는 게이지를 "게이 군", 시노 아빠는 "게이 꼬마", 아르네는 "게이지", 구미코는 업무 중 "선배".
- 아르네 독일어/프랑스어 대답(Ja/Nein/Oui)은 라틴 문자 그대로.
- 棚上げ = "보류(선반에 올려 두기)". 巽湯 다쓰미탕, 乾湯 이누이탕, ヴォークス 보크스, ヴァイラオーラ 바이라오라(바로아), 大崎鉄工所 오사키 철공소.

## 진행
- tr/ko/a01_XX.tsv (줄번호<TAB>한국어). 검사: python3 scripts/check_tr.py
- 완료: a01_01~16 전체 번역 (4891줄), UI 텍스트(syslangtext_cn.ini, help_*_cn.txt), 전체 빌드·검증·반영 완료 (HANDOFF.md 참고).
