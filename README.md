# Corona Blossom Vol.1 Gift From the Galaxy 비공식 한국어 패치 v1.0.0

개인이 만든 무료·비영리 팬 한국어 패치입니다.
원작사 Frontwing과 공식 배포처가 제작하거나 승인한 공식 제품이 아닙니다.
게임 및 원작 관련 권리는 해당 권리자에게 있습니다.

> 게임 본편이 필요합니다. Steam에서 정품을 구매해 주세요.

## 원작 게임

Frontwing이 만든 비주얼 노벨입니다. 선택지 없이 이야기를 따라 읽는 키네틱 노벨이며,
「그리자이아의 과실」 SD 캐릭터 그림을 맡았던 nanaca mai가 캐릭터 그림과 디자인을 맡았습니다.
캐릭터가 E-mote로 움직이며 표정을 바꿉니다.

- Steam: https://store.steampowered.com/app/496260/
- 시리즈: Vol.1 Gift From the Galaxy / Vol.2 The Truth From Beyond / Vol.3 Journey to the Stars (이 패치는 Vol.1용)

## 번역 범위

- 본편 대사 전체 (16개 장, 4,891줄)
- 글자로 된 UI: 메뉴바, 설정 도움말, 시스템 메시지
- 그림으로 된 UI: 타이틀 로고, 설정 화면 7개 탭, 저장·불러오기 화면, 확인 창, 대사 기록, EXTRA, INFORMATION, 시작 경고 화면, 엔드카드 말풍선
- 한글 글꼴: 나눔고딕

한국어는 게임의 **중국어(간체) 칸 자리**에 들어갑니다. 화면의 언어 이름은 모두 "한국어"로 바꿨으며, 패치를 넣은 동안에는 중국어를 쓸 수 없습니다.

## 번역 방식

이 패치의 번역은 AI(Claude)로 만든 뒤, 게임 화면에서 직접 확인하며 고쳤습니다.
어색하거나 틀린 문장이 있으면 Issues로 알려 주세요.

## 지원 환경

- Steam판 (Windows)
- 확인한 환경: Windows 11, Steam판
- 다른 판매처 판본은 확인하지 않았습니다.

## 설치

1. [Releases](../../releases/latest)에서 `patch3.xp3`를 받습니다.
   (저장소의 [`patch/patch3.xp3`](patch/patch3.xp3)와 같은 파일입니다.)
2. 게임 폴더에 넣습니다.
   보통 `C:\Program Files (x86)\Steam\steamapps\common\Corona Blossom Vol.1 Gift From the Galaxy\`
   (`data.xp3`, `patch.xp3`, `patch2.xp3`가 있는 폴더)
   Steam 라이브러리에서 게임 우클릭 → 관리 → 로컬 파일 보기로도 열 수 있습니다.
3. 게임을 켜고 언어를 **한국어**로 고릅니다.
   - 설정(SYSTEM) → Display Settings → 표시 언어에서 UI / Main Text를 한국어로
   - 또는 창 위 메뉴바의 "본문 언어" → 한국어(&C)

### 삭제

게임 폴더의 `patch3.xp3`만 지우면 원래대로 돌아갑니다.

## 알려진 문제·번역하지 않은 부분

- 이벤트 그림(SD) 속 손글씨 효과음 7장은 중국어 그대로입니다.
- EXTRA 화면 머리글의 "エクストラ"는 모든 언어가 같이 쓰는 그림이라 그대로 두었습니다.
- 엔딩 영상(ED_cn.wmv)은 수정하지 않았습니다.

## 게임에서 확인한 화면

타이틀, 설정 7개 탭, 저장·불러오기, 종료 확인 창, EXTRA, INFORMATION, 본편 대화와 대사 기록

## 폴더 구성

| 폴더 | 내용 |
|---|---|
| `patch/` | 완성 패치 파일 `patch3.xp3` |
| `translation/` | 번역문(`ko/a01_XX.tsv`: 줄번호와 한국어), 용어집, UI 문구 |
| `images/` | 한국어로 다시 그린 UI 그림(PNG) |
| `tools/` | 패치를 만드는 파이썬 스크립트와 TLG5 압축기(C), 작업 메모(`BUILD_NOTES.md`) |

## 패치 파일 정보

- `patch3.xp3` — 26,430,759 bytes, MD5 `06abbb8aa6e438535bf6038a2ca42d0e`

## 변경 기록

- v1.0.0 — 첫 공개판
