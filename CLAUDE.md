# 양주시 공원녹지 대시보드 — Claude 작업 안내

## 처음 세팅 (계정이 아니라 컴퓨터마다 한 번)
- 새로 초대된 사람이든 기존 멤버든, 새 컴퓨터·노트북에서 이 저장소를 처음 열면 세팅한다.
- 세팅 창은 자동으로 뜬다: 세션이 시작될 때 `.claude/settings.json`의 훅이 `first-run.ps1`을 실행하고, 그 컴퓨터의 `.setup-done-컴퓨터이름`이 없으면 `setup.ps1` 창을 띄운다 (바로가기, Tampermonkey, 「사용자 스크립트 허용」, 토지이음 스크립트). 브라우저의 확장 추가·허용·설치 버튼만 사용자가 누른다. 창을 닫아 버렸으면 `setup.bat`을 다시 실행한다.
- 저장소를 방금 받은 세션(다른 폴더에서 연 세션)에서는 훅이 돌지 않는다. 사용자가 저장소를 받아 달라거나 처음 세팅을 원하면 받은 뒤 바로 `setup.bat`을 실행한다 (항상 새 창으로 뜸). 그다음 아래 GitHub 연결·쓰기 권한도 확인한다.
- 브이월드 키는 `index.html`·`maps.html`의 `DEFAULT_VKEY`에 들어 있어 따로 넣을 필요 없다.
- GitHub 연결(컴퓨터마다 따로 로그인 필요): `gh auth status`로 확인하고, 안 돼 있으면 사용자 터미널에서 `gh auth login --web`으로 브라우저 승인을 받게 한다 (gh·git이 없으면 winget으로 설치 제안).
- 쓰기 권한: `gh api repos/sunjinup5-dotcom/yang-dashboard --jq .permissions.push`가 false면 저장소 주인(sunjinup5-dotcom)에게 Settings → Collaborators → Add people로 초대를 부탁하라고 안내하고, 초대 수락 후 다시 확인한다.

## 고치고 올리기
- 대시보드는 `index.html`, 주제도는 `maps.html`. main 브랜치에 push하면 GitHub Pages가 1분 안팎에 사이트를 바꾼다.
- 고치기 전 `git pull`, push 전 사용자 확인. 커밋 메시지는 「대시보드: …」「주제도: …」처럼 한국어로.
- 사용자 자료(엑셀·SHP)는 브라우저에만 저장되므로 저장소에 올리지 않는다.
