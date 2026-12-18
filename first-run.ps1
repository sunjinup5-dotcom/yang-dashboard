# Claude 세션이 시작될 때마다 불림 (.claude/settings.json의 SessionStart 훅).
# 이 PC에서 처음 세팅을 끝낸 적이 없으면(.setup-done 없음) 세팅 창을 새로 띄우고, 끝냈으면 아무것도 하지 않음.
$done = Join-Path $PSScriptRoot '.setup-done'
if (Test-Path $done) { exit 0 }
Start-Process -FilePath 'powershell.exe' -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-File',"`"$(Join-Path $PSScriptRoot 'setup.ps1')`"")
Write-Output '이 PC는 처음이라 「양주 공원녹지 대시보드 처음 세팅」 창을 띄웠습니다. 사용자에게 그 창의 안내대로 브라우저에서 세 번 누르면 된다고 알려 주세요.'
