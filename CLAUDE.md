# 양주시 공원녹지 대시보드 — Claude 작업 안내

## 처음 세팅 (브라우저마다 한 번)
- 대시보드(`index.html`)가 직접 확인한다: 열었을 때 토지이음 스크립트의 설치 표시(`html[data-yangju-userscript]`, 스크립트 1.3.0부터 대시보드 페이지에서 남김)가 없으면 캐릭터와 함께 「처음 세팅」 안내 창(Tampermonkey 설치 → 사용자 스크립트 허용 → 스크립트 설치)을 띄운다. 「나중에」는 그 탭에서만, 「보기만 할 거라 필요 없어요」는 그 브라우저에서 계속 숨김. 주소 끝 `#setup`은 시험용 강제 열기 (사용자 안내·PPT에는 적지 않는다).
- 사용자 PC에서 저절로 실행되는 것은 없다 (예전 Claude 세션 시작 훅은 보안상 뺌). `setup.bat`은 바탕화면 바로가기까지 한 번에 하고 싶을 때만 직접 실행 (사용자가 원하면 실행해 준다, 항상 새 창으로 뜸).
- 브이월드 키는 `index.html`·`maps.html`의 `DEFAULT_VKEY`에 들어 있어 따로 넣을 필요 없다.
- GitHub 연결(컴퓨터마다 따로 로그인 필요): `gh auth status`로 확인하고, 안 돼 있으면 사용자 터미널에서 `gh auth login --web`으로 브라우저 승인을 받게 한다 (gh·git이 없으면 winget으로 설치 제안).
- 쓰기 권한: `gh api repos/sunjinup5-dotcom/yang-dashboard --jq .permissions.push`가 false면 저장소 주인(sunjinup5-dotcom)에게 Settings → Collaborators → Add people로 초대를 부탁하라고 안내하고, 초대 수락 후 다시 확인한다.

## 고치고 올리기
- 대시보드는 `index.html`, 주제도는 `maps.html`. main 브랜치에 push하면 GitHub Pages가 1분 안팎에 사이트를 바꾼다.
- 고치기 전 `git pull`, push 전 사용자 확인. 커밋 메시지는 「대시보드: …」「주제도: …」처럼 한국어로.
- 사용자 자료(엑셀·SHP)는 브라우저에만 저장되므로 저장소에 올리지 않는다.
