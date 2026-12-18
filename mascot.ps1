# 처음 세팅 환영 화면: 픽셀 캐릭터가 뜨는 작은 창 (setup.ps1이 불러 씀)
# Show-Mascot '제목' '설명' 밀리초  → 그 시간이 지나거나 창을 누르면 닫힘
Add-Type -AssemblyName System.Windows.Forms, System.Drawing

$script:MascotGrid = @(
  '..########..',
  '..#E####E#..',
  '############',
  '############',
  '..########..',
  '..#.#..#.#..',
  '..#.#..#.#..'
)

# 완료 창용 눈웃음(^ ^): 칸을 두 배로 쪼개 눈을 ^ 모양으로
$script:MascotSmile = @()
foreach ($r in $script:MascotGrid) { $w = -join ($r.Replace('E', '#').ToCharArray() | ForEach-Object { "$_$_" }); $script:MascotSmile += $w; $script:MascotSmile += $w }
foreach ($c in 6, 16) {
  foreach ($p in @(@(2, $c), @(2, ($c + 1)), @(3, ($c - 1)), @(3, ($c + 2)))) {
    $row = $script:MascotSmile[$p[0]].ToCharArray(); $row[$p[1]] = 'E'; $script:MascotSmile[$p[0]] = -join $row
  }
}

function New-MascotForm([string]$title, [string]$sub, [switch]$Smile) {
  $grid = if ($Smile) { $script:MascotSmile } else { $script:MascotGrid }
  $u = if ($Smile) { 10 } else { 20 }
  $bg = [Drawing.Color]::FromArgb(243, 242, 238)
  $f = New-Object Windows.Forms.Form
  $f.FormBorderStyle = 'None'; $f.StartPosition = 'CenterScreen'; $f.TopMost = $true
  $f.ClientSize = New-Object Drawing.Size(360, 440); $f.BackColor = $bg; $f.ShowInTaskbar = $false

  $box = New-Object Windows.Forms.PictureBox
  $box.SetBounds(0, 40, 360, 220); $box.BackColor = $bg; $box.Tag = @{ g = $grid; u = $u }   # 그릴 때는 이 함수가 끝난 뒤라 Tag로 넘김
  $box.Add_Paint({ param($s, $e)
    $grid = $s.Tag.g; $u = $s.Tag.u
    $x0 = (360 - $grid[0].Length * $u) / 2; $y0 = (220 - $grid.Count * $u) / 2
    $body = New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(217, 119, 87))
    for ($r = 0; $r -lt $grid.Count; $r++) {
      $row = $grid[$r]
      for ($c = 0; $c -lt $row.Length; $c++) {
        $ch = $row[$c]
        if ($ch -eq '.') { continue }
        $br = if ($ch -eq 'E') { [Drawing.Brushes]::Black } else { $body }
        $e.Graphics.FillRectangle($br, $x0 + $c * $u, $y0 + $r * $u, $u, $u)
      }
    }
    $body.Dispose()
  })
  $f.Controls.Add($box)

  $t = New-Object Windows.Forms.Label
  $t.Text = $title; $t.Font = New-Object Drawing.Font('Malgun Gothic', 17, [Drawing.FontStyle]::Bold)
  $t.TextAlign = 'MiddleCenter'; $t.SetBounds(0, 280, 360, 44); $t.ForeColor = [Drawing.Color]::FromArgb(20, 20, 20)
  $f.Controls.Add($t)

  $d = New-Object Windows.Forms.Label
  $d.Text = $sub; $d.Font = New-Object Drawing.Font('Malgun Gothic', 10.5)
  $d.TextAlign = 'TopCenter'; $d.SetBounds(20, 328, 320, 80); $d.ForeColor = [Drawing.Color]::FromArgb(90, 90, 90)
  $f.Controls.Add($d)

  foreach ($c in @($f, $box, $t, $d)) { $c.Add_Click({ $f.Close() }) }
  return $f
}

function Show-Mascot([string]$title, [string]$sub, [int]$ms = 2500, [switch]$Smile) {
  try {
    $f = New-MascotForm $title $sub -Smile:$Smile
    $tm = New-Object Windows.Forms.Timer; $tm.Interval = $ms
    $tm.Add_Tick({ $tm.Stop(); $f.Close() }); $tm.Start()
    [void]$f.ShowDialog(); $tm.Dispose(); $f.Dispose()
  } catch { }   # 화면을 못 띄워도 세팅은 계속
}
