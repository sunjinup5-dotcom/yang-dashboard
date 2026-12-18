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

function New-MascotForm([string]$title, [string]$sub) {
  $bg = [Drawing.Color]::FromArgb(243, 242, 238)
  $f = New-Object Windows.Forms.Form
  $f.FormBorderStyle = 'None'; $f.StartPosition = 'CenterScreen'; $f.TopMost = $true
  $f.ClientSize = New-Object Drawing.Size(360, 440); $f.BackColor = $bg; $f.ShowInTaskbar = $false

  $box = New-Object Windows.Forms.PictureBox
  $box.SetBounds(0, 40, 360, 220); $box.BackColor = $bg
  $box.Add_Paint({ param($s, $e)
    $u = 20; $x0 = (360 - 12 * $u) / 2; $y0 = (220 - 7 * $u) / 2
    $body = New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(217, 119, 87))
    for ($r = 0; $r -lt $script:MascotGrid.Count; $r++) {
      $row = $script:MascotGrid[$r]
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

function Show-Mascot([string]$title, [string]$sub, [int]$ms = 2500) {
  try {
    $f = New-MascotForm $title $sub
    $tm = New-Object Windows.Forms.Timer; $tm.Interval = $ms
    $tm.Add_Tick({ $tm.Stop(); $f.Close() }); $tm.Start()
    [void]$f.ShowDialog(); $tm.Dispose(); $f.Dispose()
  } catch { }   # 화면을 못 띄워도 세팅은 계속
}
