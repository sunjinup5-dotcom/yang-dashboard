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

## 양주 전용 / 타 시군용
- 같은 `index.html`·`maps.html`을 씀. 주소에 `?app=general`이 있으면 타 시군용(`general/` 주소가 그리로 넘겨 줌): IndexedDB `park-dash-general`, localStorage 키 앞에 `g:`, 주제도 저장 칸 `g<시군코드>/`. 코드에서 localStorage는 `LS.get/set/del`로만 쓴다.
- 양주 전용(주소에 아무것도 없음)은 양주시 고정, 지역 단추 숨김. 자료는 Dropbox `52. 기초자료 분석\대시보드 자료(양주)`(비교현황·연속주제도·주제도 하위 폴더)를 폴더 허용(File System Access, 「방문할 때마다 허용」)으로 열 때마다 읽는다. 폴더 핸들은 IndexedDB `yangju-dash`의 `data_dir`.
- 양주 그림은 직접 만든다: 다른 프로그램(Antigravity 등)이 만든 보고서 ZIP·현황백판 PNG·공원 SHP는 자동으로 읽지 않는다. 도시계획시설·지역지구는 발주처 제공 연속주제도(`연속주제도\*.shp`, Bessel 중부 EPSG:5174, 코드는 MNUM 21~26째 글자)를 브이월드보다 먼저 쓴다(maps.html `LOCAL_TH`·`TH_NAME`, index.html `loadLocalParks`). 연속주제도에 없는 것만 브이월드·OSM·DEM 등 공개 API로.
- 양주 토지소유(2-53·도5·도6·분석2)는 양주 자료 폴더 `토지소유`(발주처 토지대장 × 연속지적도를 PNU로 이은 SHP: `토지소유_필지`, `연속국공유지_1만㎡이상`)를 읽는다(`ownRead`/`buildOwnAll`). 토지대장의 소유자명·주소는 절대 저장하거나 깃허브에 올리지 않는다.
