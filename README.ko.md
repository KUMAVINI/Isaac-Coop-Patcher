# <img src="assets/icon.svg" width="36" alt=""> Isaac Coop Patcher

[English](README.md) · **한국어**

모드를 켜고 친구와 **탐욕 모드**를 플레이할 때 흰색 방에 들어가면 자꾸 멀티 연결이 끊겼습니다. 그 문제를 해결하고, 매번 모드를 끄지 않고도 함께 플레이할 수 있도록 이 패처를 만들었습니다.

Steam판 **The Binding of Isaac: Repentance+**에서 온라인 협동 플레이 중 모드를 사용할 수 있게 해 줍니다. Co-op Enhanced가 설치되어 있으면 탐욕 모드의 흰색 방 판정도 함께 수정합니다.

**Windows 10/11 x64** · [다운로드](https://github.com/KUMAVINI/Isaac-Coop-Patcher/releases) · [문제 신고](https://github.com/KUMAVINI/Isaac-Coop-Patcher/issues)

<img src="assets/preview.png" width="650" alt="Isaac Coop에서 게임 설치 경로와 전체 패치 상태를 확인하는 화면">

> [!IMPORTANT]
> 친구 전용 로비에서 사용하세요. 패치 적용과 복원은 임시 복사본으로 테스트했습니다. 수정 후 두 명이 탐욕 모드에서 흰색 방에 들어가 연결이 유지되는 것을 확인했습니다. 다른 모드 조합에서는 결과가 달라질 수 있습니다.

## 두 PC에서 각각 실행하기

1. 세이브를 백업하고 게임을 종료합니다. 게임 빌드와 활성화한 모드, 모드 버전, 설정을 맞춥니다. Co-op Enhanced의 보물방 배정 설정도 확인하세요.
2. GitHub Releases에서 **IsaacCoop-win64.exe** 하나만 내려받아 실행하세요. 소스 코드와 별도 아이콘 파일은 필요 없습니다. Steam 라이브러리를 자동 검색합니다. 경로가 비어 있거나 다른 설치본을 쓰려면 **찾아보기**로 isaac-ng.exe를 선택하세요.
3. **전체 패치**를 누릅니다. 기존 온라인 모드 패치가 감지되면 그대로 둡니다. Co-op Enhanced가 있으면 흰색 방 수정도 적용합니다. Co-op Enhanced 자체는 따로 설치해야 합니다.
4. 두 PC에서 **적용 완료**가 표시되면 게임을 실행하세요. Co-op Enhanced를 쓴다면 양쪽 모드 메뉴에서 `isaac_coop_silver` 모드가 켜져 있는지 확인한 뒤 친구 전용 로비에서 새 게임을 시작하세요. 설치된 항목만 검사하므로 Co-op Enhanced가 없어도 적용 완료로 표시됩니다.

## 흰색 방에서 왜 연결이 끊겼나요?

연결이 끊긴 시점의 로그를 확인해 보니 한쪽에만 아이템 두 개와 몬스터 두 마리가 생성되어 있었습니다. 두 PC가 같은 방을 다르게 처리한 원인으로 보물방 판정 순서를 의심했습니다.

Co-op Enhanced는 일반 보물방과 탐욕 모드의 흰색 방에 같은 방 타입을 사용합니다. Lua의 `pairs` 순서에 따라 일반 보물방 설정이 먼저 선택될 수 있습니다. 게임 시작 시 창작마당 업데이트로 모드 파일이 교체될 수 있어 별도 로컬 모드인 `mods/isaac_coop_silver/main.lua`를 설치합니다. Co-op Enhanced의 흰색 방 판정 조건을 사용해 양쪽 배정 설정이 달라도 이 방에서는 추가 아이템 받침대를 생성하지 않습니다. 오프라인에도 적용되며 다른 방에서는 기존 설정을 따릅니다.

패처의 적용 상태는 파일만 검사합니다. 흰색 방에 들어간 뒤 양쪽 로그에서 `[Isaac Coop] Silver Room: vanilla pedestals`가 찍혔는지 확인하세요.

### 연결이 다시 끊긴다면

- 탐욕 모드에서 흰색 방에 들어가 양쪽의 아이템 수와 종류를 비교하세요. 하나를 집고 나갔다가 다시 들어가 연결이 유지되는지 확인하세요.
- 다음 층과 Greedier 모드에서도 반복하고, 일반 모드의 황금 보물방이 기존 설정대로 동작하는지 확인하세요. 호스트를 바꿔 한 번 더 확인하면 좋습니다.
- 연결이 끊기면 게임을 다시 실행하기 전에 두 PC에서 문서/My Games/Binding of Isaac Repentance+/log.txt를 따로 보관하세요. 공개 이슈에는 사용자명, 경로, Steam ID 등을 지우고 방 진입 전후의 Room, Desync detected, Desyncd Entities 줄과 모드 설정만 공유하세요.

## 지원 범위와 복원

Windows 10/11 x64용 PySide6 앱입니다. Python과 Qt, 아이콘, 패치 도구가 EXE에 포함됩니다. 실행 중에는 임시 폴더에 구성 요소를 풀고 Windows의 .NET Framework 4.x를 사용합니다. 서명되지 않은 시험판입니다. 현재 확인한 9,581,064바이트 게임 빌드의 PE 헤더 일부와 패치 지점 전후 코드를 검사합니다. Co-op Enhanced는 mods/coop_enhanced_3711103859/CoopEnhanced/CoopTreasure/main.lua의 지원 버전을 확인합니다. 다른 빌드나 모드 업데이트는 지원 확인이 필요합니다.

**백업 복원**을 선택하면 수정되지 않은 로컬 스크립트를 제거하고 이 도구가 만든 `.isaaccoop.orig` 백업으로 복원합니다. 기존 패처 변경 사항은 유지됩니다. 변경은 파일별로 처리하므로 쓰기 오류가 나면 결과를 확인하고 복원을 실행하세요. 업데이트 전에 복원하는 편이 좋습니다. 업데이트로 백업과 현재 파일이 맞지 않으면 중단합니다. 이때 오래된 백업을 게임 폴더 밖에 보관하고 Steam 무결성 검사와 창작마당 모드 재설치로 원본을 확인하세요.

## 개발 및 검증

Windows에서 Python 3.13과 .NET Framework 4.x를 사용해 빌드합니다. GitHub Releases에는 빌드 결과물 중 `release/IsaacCoop-win64.exe` 하나만 첨부합니다. 테스트에는 지원 버전의 Co-op Enhanced 원본 또는 이 도구의 백업이 있는 게임 폴더를 지정하세요.

    py -3.13 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements-dev.txt
    .\build.cmd
    .venv\Scripts\python test.py "D:\SteamLibrary\steamapps\common\The Binding of Isaac Rebirth"

테스트는 임시 복사본으로 실행합니다. 기존 패치가 있는 로컬 게임과 온라인 진입 분기를 원래 값으로 돌린 테스트 파일을 사용했습니다. 순정 Steam 설치 환경은 아직 검증하지 않았습니다.

## 참고 자료

온라인 진입 조건은 [xADDBx/Isaac-Online-Modded](https://github.com/xADDBx/Isaac-Online-Modded)를 참고했습니다. 독립적으로 작성한 비공식 도구이며 게임, 창작마당 모드 및 원본 백업을 배포하지 않습니다.

## 라이선스

[MIT 라이선스](LICENSE)
