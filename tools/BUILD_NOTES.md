# v1.1.0 이어서 (2026-12-10) — 남은 이벤트 그림

- `tools/v11/draw_cg.py` (결과 PNG 5장은 원본 CG가 거의 그대로라 저장소에 안 넣음, 빌드 전에 직접 만들 것): sd103b2/sd103c(말풍선, 중국어판 위에 찍찍 말풍선을 겹침), sd104d(효과음), sd104e·sd104背景e(포스터)
- sd104d: 글자 자리가 판마다 달라서, 일본어 글자 자리(sd104アルネd漫符2 알파)에는 영어·중국어판 중 글자가 없는 쪽 픽셀을 씀.
  영어·중국어 글자 자리는 바깥에서 확실한 부분을 닫힘 연산으로 넓혀 추정. 세 판이 모두 겹친 곳만 손으로 메움(상자 테두리는 직선을 이어 그림)
  판마다 선화가 1px쯤 어긋나 있어서, 픽셀마다 세 판 중 다수결로 고르면 선이 겹쳐 보임(쓰면 안 됨)
- 포스터: sd104e는 sd104背景e를 (27,56)만큼 잘라낸 위치. 글자 칸은 흰 종이로, 하트는 매개변수 곡선으로 새로 그림
- imagenamemap의 sd 항목 7개 모두 ko 줄 추가(빌드 assert 15). 게임 안에서 `world_object.getImageName("sd104d")` → `sd104d_ko` 확인, 읽은 그림이 원본 PNG와 픽셀까지 같음
- sd103b2/sd103c의 중국어판(SD103b2_cn.png 등)은 patch.xp3에 있음(파일 이름이 대문자 SD)

# v1.1.0 (2026-12-09) — 한국어를 네 번째 언어(ko)로

v1.0.0은 중국어 칸을 한국어로 바꿨지만, v1.1.0은 언어 목록에 ko를 새로 넣는다. 중국어·일본어·영어 파일은 손대지 않음.
빌드: `tools/v11/build_v11.py` (경로는 `tools/v11/common.py` 맨 위 설명). 결과물은 저장소 빌드와 시험 빌드가 바이트까지 같음(MD5 ea8e0a2dc1b265e7463e8fe8ac863337).

## 방식
- `multilang.tjs`(평문 스크립트)에 `tools/v11/ko_core.tjs`를 끼워 넣음
  - `SystemConfig.multiLangLanguageTags`/`LanguageTags`에 "ko" 추가, 글꼴 `MessageDefaultFontFaceMap.ko = "나눔고딕"`
  - 대사: `StorageData.getText` 훅. 결과의 `language` 배열(jp,en,cn)에 ko 칸을 덧붙임. 한국어는 `ko_text.txt`(파일, 번호=대사 순서+1, 화자, 본문, 검색, 읽기)
  - 장 제목 `title` 배열은 상수라 새 배열로 바꿔 넣음(`add`/`assign` 쓰면 안 됨, assign은 키·값 쌍이 됨)
  - 설정·첫 실행 언어 선택 화면의 언어 이름표: pimg마다 이름표 레이어가 "中文" 하나뿐이라, `CustomOption.internalCopyLanguageButton` 훅에서
    ko 이름표(한국어 UI가 아닐 때)와 cn 이름표(한국어 UI일 때)를 `kolabel_conf.func`/`kolabel_ls.func`로 다른 pimg에서 읽어 옴.
    따로 읽은 정의는 위치 기준이 달라 ox/oy를 원래 요소 기준으로 고침. Dictionary는 `(Dictionary.assign incontextof d)(src)`로 복사
  - 같은 .func 안에서 psd를 바꿔 같은 요소(@language)에 상태를 더하면 요소가 통째로 깨짐(이름표 전부 빈칸) → 위 훅 방식으로 바꿈
- UI 그림: `GetUIFile("x.pimg")`가 `x_ko.pimg`를 찾음. backlog/extra/information/title .func 첫 줄을 `psd,&GetUIFile(...)`로 바꾸고
  `LangSel("cn")` 줄을 `LangSel("ko")`로 하나씩 더 둠. pimg는 v1.0.0에서 한국어로 만든 것을 `_ko` 이름으로(원래 해시 그대로) 다시 씀
- 엔진은 파일 해시를 검사하지 않으므로, 아무 파일 바이트나 같은 해시로 다른 이름에 넣어도 됨(v1 pimg → *_ko.pimg)
- 그림 이름 바꾸기 표 `imagenamemap.txt`, 언어 팝업 `langsel_popup.csv`, 메뉴 문구 `syslangtext_ko.ini`(+ jp/en/cn에 ko 항목), 도움말 `help_*_ko.txt`
- 글꼴: `embfontlist.tjs`에 새 묶음 "NanumGothic-OFL.txt" → 나눔고딕(NanumGothic.ttf). 라이선스 파일도 같이 넣음
- EXTRA 머리글: extra_ko.pimg의 중국어 그룹 title 레이어(11882)만 "엑스트라"로 바꿈(TLG5 raw 블록, 파일 끝에 붙임)
- 효과음 겹침 그림 2장(images/v11, `draw_images.py`). 글자가 박힌 CG(sd104d/e)와 포스터는 원본 그림 복원 품질이 낮아 일본어 그대로 둠
- 엔딩 영상: `movie.ks`가 cn만 ED_cn을 쓰므로 ko는 원본 ED.wmv(제작진 크레디트, 가사 자막 없음)

## 원본 텍스트 읽기
- 특수 XOR 때문에 복호한 원본에 글자가 1~2개 깨지는 파일이 있음. 게임 엔진으로 직접 읽어 비교해서 `common.py`의 FIX 표로 고침
  - 방법: 원본 암호문을 원래 해시 그대로 다른 이름(kosrc_…)으로 patch4.xp3에 넣고, TJS에서 `Array.load` → `save`로 저장 (`test/` 참고)
- `archive.xp3>파일` 경로는 이 엔진에서 아카이브를 가리지 않음(가장 나중 것이 읽힘)

## 게임 안 시험 (tools/v11/test)
- `KO_PROBE=test/probe_all.tjs python -X utf8 build_v11.py patch4.xp3 --test` → 게임 폴더에 patch4.xp3로 넣고 실행
- 시험 스크립트는 4초마다 한 단계씩 실행(화면 전환 → `kag.fore.base` 아래 레이어를 합성해 BMP 저장), 기록은 게임 폴더 kodbg_log.txt
- 시험이 언어 설정을 바꾸면 끝에 반드시 `SetUILanguageType(2); SetLanguageType(2); kag.saveSystemVariables()`로 되돌릴 것
  (ko(3)로 저장된 채 v1.0.0으로 돌아가면 언어 번호가 맞지 않음)
- 패널(INFORMATION, 언어 팝업)은 이 합성 방식으로 찍히지 않음

# Corona Blossom Vol.1 한글패치 인계 메모 (2026-11-30 UI 그림 반영)

## 상태
- 1편 대사 16개 파일 전체 번역 완료(4,891줄), patch3.xp3 빌드·되읽기 검증 후 게임 폴더에 반영.
- 게임 안에서 언어를 **简体中文(중국어) 칸**으로 고르면 한국어가 나온다. (중국어 칸을 한국어로 교체한 방식)
- 반영 파일: 게임 폴더\patch3.xp3 (26,430,759바이트, md5 06abbb8aa6e438535bf6038a2ca42d0e, UI 그림까지 한국어)
- 이전 판(대사·글자 UI만): patch3_v1_dialog_only.xp3

## patch3.xp3 구성
- a01_01~a01_16.ks.scn: 중국어 칸 본문·이름·백로그를 한국어로 교체 (원래 해시 유지, 바뀐 바이트만 재암호화)
- embfontlist.tjs: 思源黑体B → NanumGothic.ttf (기증 해시 0xcd7dd107)
- NanumGothic.ttf (기증 해시 0x2483d71e)
- syslangtext_cn.ini: 메뉴바·대화상자 문구 한국어 (기증 해시 0x51fcb3a7). 원본에 키가 빠져 있던 ErrorSaveSystemVars 줄도 채움
- help_conf_cn.txt: 설정 화면 도움말 (기증 해시 0x22d09f8b)
- help_file_cn.txt / help_voice_cn.txt: 저장·음성 화면 도움말 (원래 해시 재사용, 파일 전체가 앞 구역 안이고 원본보다 작게, UTF-8 BOM)
- 기증 해시는 여러 파일이 같이 써도 됨(시험 확인). PNG들은 0x8fb400a9를 같이 씀.

## UI 그림 (2026-11-30 추가)
- 중국어 칸을 한국어로 쓰는 방식 유지. 언어 이름도 전부 "한국어"로: 설정 화면 언어 버튼(config_cn/config/config_jp), 언어 선택 화면(langselect), 언어 팝업 PNG, 일본어·영어 메뉴바(syslangtext_jp/en.ini의 _cn 항목)
- pimg 11개(config_cn·config·config_jp·dialog_cn·file_common_cn·file_edit_cn·backlog·extra·information·title·langselect): 원래 해시·암호문 유지, 새 레이어 TLG5(LZSS 압축, native/libtlglzss.so)를 파일 끝에 붙이고 덩어리 위치/길이 배열 값만 제자리 수정
  * 주의: 배열을 파일 끝으로 옮기면 게임이 시작 중 꺼짐(시험으로 확인). 배열 폭(2~3바이트) 안에 들어가야 함
  * 레이어 폭 변경: config_cn 13334·13330 (奏 → 가나데) 42/36 → 72
- PNG 10개(ecs100~104_cn 엔드카드 말풍선, ecs_logo_cn·ec_logo_cn 로고, warning2_cn 시작 경고, langsel_popup nm/ov): 기증 해시 0x8fb400a9 하나를 같이 씀
  * warning2_cn: 원본이 깨져 있어 BG01作業場_昼_l 배경(깨끗)에 흰 막(0.658)을 씌워 다시 만들고 나눔스퀘어라운드로 글자 새로 씀(scripts/warning_ko.py)
  * ec_logo_cn: 원본·일본어판 모두 깨져서 타이틀 로고(한국어)를 1.22배로 같은 자리에 둠
- 빌드: python3 scripts/build_patch.py (안에서 build_ui.py 실행) / 검증: verify_patch.py, verify_ui.py, verify_ui_archive.py
- 25MB 넘는 파일은 SendUserFile로 올린 뒤 fileUuid로 게임 폴더에 넣어야 함

## UI 게임 화면 점검 (2026-11-30)
- 타이틀 로고(코로나 블로섬/은하에서 온 선물), 설정 7개 탭 전부, 불러오기·저장 화면, 종료 확인 창, EXTRA, INFORMATION, 대사 기록 버튼 확인
- 확인 못 한 것: 시작 경고·언어 선택 화면(첫 실행 때만 나오는 듯), 저장 편집 버튼(세이브가 없어 안 만듦), 엔드카드(엔딩 뒤)

## 아직 남은 그림
- SD 이벤트 그림의 손글씨 효과음(SD103b2_cn, SD103c_cn, sd103あるねc漫符1_cn, sd104d/e_cn, sd104アルネd漫符2_cn, sd104背景e_cn) — 중국어 그대로
- EXTRA 화면 머리글의 "エクストラ"(공용 그림), ED_cn.wmv(엔딩 영상)
- 메뉴 언어 표시가 일본어·영어 UI 모드에서 "한국어"로 바뀌었는지는 게임 안에서 안 봄(파일 되읽기로만 확인)

## 다시 빌드하는 법
1. 번역 수정: tr/ko/a01_XX.tsv (줄번호<TAB>한국어), UI는 tr/ui/*.py 실행해서 tr/ui/* 다시 생성
2. python3 scripts/check_tr.py   (누락·%D 코드 개수·가나 섞임 검사)
3. python3 scripts/build_patch.py  → build/patch3.xp3
4. python3 scripts/verify_patch.py → TOTAL_PROBLEMS 확인

## 검증 결과 (verify_patch.py)
- 16개 파일 모두: 한국어 본문·백로그·이름이 번역본과 일치, 영어 칸 변화 0
- 일본어 칸 변화 1줄: a01_03 169번 「……茱萸子…………。」 — 일본어·중국어가 같은 배열을 공유해서 일본어 모드에서도 한국어로 보임(한국어 모드에는 영향 없음)
- 일본어=중국어이고 문장 부호만 다른 줄(「？」 등 58줄)은 원문 그대로 둠
- UI 6개 파일 원본과 일치, 게임 폴더 파일 md5 일치

## 게임 화면 점검 (2026-11-30)
- 처음부터 끝까지 Ctrl 건너뛰기로 진행하며 a01_01·03·08·09·11·12·14·15·16 장면을 표본으로 확인: 대사·화자 이름·줄바꿈·하트 기호·≪≫ 정상, 엔딩 크레딧까지 멈춤 없이 진행
- 대사 기록(백로그), 설정 화면 도움말, 저장·음성 화면 도움말, 글꼴 선택 창(나눔고딕 (한국어)), 문자 표시 샘플 정상
- 메뉴바: 처음엔 화면/본문 언어/도구가 영어로 남아 있었음(중국어판 원본이 영어로 둔 항목) → 번역 추가해 재빌드, "파일(F) 화면(S) 본문 언어(L) 도구(T) 도움말(H)" 확인
- 점검 중 Steam 도전 과제가 풀림(사용자 동의함)

## 아직 안 한 것 / 알려진 한계
- config_cn.func는 그림 레이어 배치 파일이라 손대지 않음.
- 특수 XOR 위치를 모르기 때문에, 대사 파일 앞부분(64KB 안)에서 바뀐 바이트가 특수 위치와 겹치면 해당 바이트가 깨질 수 있음(확률 낮음, 시험판 a01_01은 정상).
- help_file/help_voice는 원래 해시 재사용이라 앞 구역 특수 위치가 파일 안에 있으면 글자 1개가 깨질 수 있음(확률 약 3%).
- KoreanPatch_work 폴더의 data.xp3.part*, patch.xp3.part* (약 1.4GB)는 분석용 임시 사본이라 지워도 됨.

## 2·3편
- 같은 방식(PSB 중국어 칸 교체)으로 갈 수 있을 것. 아카이브·키는 편마다 다시 확인.
