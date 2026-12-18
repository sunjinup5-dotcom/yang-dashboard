# 양주시 공원녹지 대시보드 - 처음 한 번 세팅
# Claude로 이 폴더를 처음 열면 자동으로 실행됩니다 (.claude/settings.json). 직접 실행하려면 setup.bat를 두 번 누르세요.
$ErrorActionPreference = 'Stop'
$SITE  = 'https://sunjinup5-dotcom.github.io/yang-dashboard/'
$MAPS  = $SITE + 'maps.html'
$USERJS = $SITE + 'eum-gosi-pdf.user.js'
$DONE  = Join-Path $PSScriptRoot ".setup-done-$env:COMPUTERNAME"   # 컴퓨터마다 따로 (OneDrive로 폴더가 동기화돼도 새 컴퓨터는 다시 세팅)

function Pause-Step($msg) { Write-Host ''; Read-Host "  $msg 끝났으면 Enter" | Out-Null }

$mascot = Join-Path $PSScriptRoot 'mascot.ps1'
if (Test-Path $mascot) { . $mascot; Show-Mascot 'Welcome!' "양주시 공원녹지 대시보드`n처음 세팅을 시작할게요" 2500 }

Write-Host '==============================================' -ForegroundColor Green
Write-Host '  양주시 공원녹지 대시보드 처음 세팅' -ForegroundColor Green
Write-Host '==============================================' -ForegroundColor Green

# 1) 브라우저 찾기 (크롬 우선, 없으면 엣지)
$chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
$edge   = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($chrome) { $br = $chrome; $isChrome = $true; $tmId = 'dhdgffkkebhmkfjojejmpbldmpobfkfo'; $ud = "$env:LOCALAPPDATA\Google\Chrome\User Data"; Write-Host '[1/5] 브라우저: 크롬' }
elseif ($edge) { $br = $edge; $isChrome = $false; $tmId = 'iikmkjmpaadaobahmlepeloendndfphd'; $ud = "$env:LOCALAPPDATA\Microsoft\Edge\User Data"; Write-Host '[1/5] 브라우저: 엣지' }
else { Write-Host '크롬이나 엣지가 없습니다. 크롬을 설치한 뒤 setup.bat를 다시 실행하세요.' -ForegroundColor Red; Read-Host 'Enter'; exit 1 }
function Open-Url($u) { Start-Process -FilePath $br -ArgumentList $u }

# 2) 바탕화면 바로가기
$desk = [Environment]::GetFolderPath('Desktop')
"[InternetShortcut]`r`nURL=$SITE`r`n" | Set-Content -Encoding ASCII (Join-Path $desk '양주 공원녹지 대시보드.url')
"[InternetShortcut]`r`nURL=$MAPS`r`n" | Set-Content -Encoding ASCII (Join-Path $desk '양주 주제도.url')
Write-Host '[2/5] 바탕화면에 「양주 공원녹지 대시보드」「양주 주제도」 바로가기를 만들었습니다.'

# 3) Tampermonkey 확장 (이미 깔려 있으면 건너뜀)
$hasTm = Get-ChildItem -Path $ud -Directory -ErrorAction SilentlyContinue | Where-Object { Test-Path (Join-Path $_.FullName "Extensions\$tmId") }
if ($hasTm) { Write-Host '[3/5] Tampermonkey: 이미 설치되어 있어 건너뜁니다.' }
else {
  Write-Host '[3/5] Tampermonkey 확장 설치 페이지를 엽니다 → 「Chrome에 추가」(엣지는 「받기」)를 누르세요.'
  if ($isChrome) { Open-Url "https://chromewebstore.google.com/detail/tampermonkey/$tmId" }
  else { Open-Url "https://microsoftedge.microsoft.com/addons/detail/tampermonkey/$tmId" }
  Pause-Step '설치가'
}

# 4) 사용자 스크립트 허용
if ($isChrome) {
  Write-Host '[4/5] 확장 세부정보 창을 엽니다 → 「사용자 스크립트 허용」을 켜세요 (이미 켜져 있으면 그냥 Enter).'
  Open-Url "chrome://extensions/?id=$tmId"
} else {
  Write-Host '[4/5] 확장 관리 창을 엽니다 → 왼쪽 아래 「개발자 모드」를 켜세요 (이미 켜져 있으면 그냥 Enter).'
  Open-Url 'edge://extensions/'
}
Pause-Step '켜기가'

# 5) 토지이음 스크립트 설치 → 대시보드 열기
Write-Host '[5/5] 토지이음 스크립트 설치 창을 엽니다 → Tampermonkey 화면에서 「설치」(또는 「업데이트」)를 누르세요.'
Open-Url $USERJS
Pause-Step '설치가'

if (Get-Command Show-Mascot -ErrorAction SilentlyContinue) { Show-Mascot '세팅 완료!' "이제 대시보드를 쓸 수 있어요`n(창을 누르면 닫혀요)" 3000 }
Open-Url $SITE
Get-Date -Format 'yyyy-MM-dd HH:mm' | Set-Content -Encoding ASCII $DONE
Write-Host ''
Write-Host '세팅 완료! 대시보드가 열렸습니다. 브이월드 키는 이미 들어 있습니다.' -ForegroundColor Green
Write-Host '고시문 「새 창」을 쓰려면 주소창 오른쪽의 팝업 차단 아이콘에서 「항상 허용」을 고르세요.'
Read-Host '창을 닫으려면 Enter' | Out-Null
