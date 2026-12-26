# Experimental: watches the Claude desktop app for its Stop button and tells
# Claude Buddy when it disappears. To guess the kind of work it compares the
# window's element names before and after; only the kind leaves this script.
# Run with -Goster to print what it sees.
param([switch]$Goster, [int]$ParentId = 0)

Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$buttons = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
    [System.Windows.Automation.ControlType]::Button)

function Get-Snapshot($windows) {
    $c = @{ code = 0; video = 0; image = 0; file = 0; picture = 0; links = 0 }
    foreach ($w in $windows) {
        try {
            foreach ($e in $w.FindAll('Descendants', [System.Windows.Automation.Condition]::TrueCondition)) {
                $n = $e.Current.Name
                $t = $e.Current.ControlType.ProgrammaticName
                if ($t -eq 'ControlType.Image' -or $t -eq 'ControlType.Document') { $c.picture++ }
                if ($t -eq 'ControlType.Hyperlink') { $c.links++ }
                if ($n -match 'copy code|kodu kopyala|\.(py|js|ts|html|css|java|cs|cpp|ps1|bat|sh)\b') { $c.code++ }
                if ($n -match '\.(mp4|mov|webm|gif)\b') { $c.video++ }
                if ($n -match '\.(png|jpe?g|svg|webp)\b') { $c.image++ }
                if ($n -match '\.(pdf|docx?|xlsx?|pptx?|csv|zip|txt|md)\b') { $c.file++ }
            }
        } catch { }
    }
    return $c
}

function Get-Kind($old, $new) {
    if ($new.video -gt $old.video) { return 'video' }
    if ($new.code -gt $old.code) { return 'code' }
    if ($new.image -gt $old.image) { return 'image' }
    if ($new.file -gt $old.file) { return 'file' }
    if ($new.picture -gt $old.picture) { return 'image' }
    if ($new.links - $old.links -ge 3) { return 'search' }
    return 'message'
}

$before = $null
$busy = $false
$quiet = 0
$last = ''
Write-Host 'Izleniyor... Durdurmak icin Ctrl+C.'

while ($true) {
    if ($ParentId -and -not (Get-Process -Id $ParentId -ErrorAction SilentlyContinue)) { break }
    $names = @()
    $windows = @()
    foreach ($p in Get-Process claude -ErrorAction SilentlyContinue |
             Where-Object { $_.MainWindowHandle -ne 0 }) {
        try {
            $window = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
            $windows += $window
            foreach ($b in $window.FindAll('Descendants', $buttons)) {
                $names += $b.Current.Name
            }
        } catch { }
    }

    if ($Goster) {
        $text = ($names | Where-Object { $_ } | Sort-Object -Unique) -join ' | '
        if ($text -ne $last) {
            $last = $text
            Write-Host "[$($names.Count) dugme] $text`n"
        }
    }

    if ($names -match '^stop|durdur') {
        if (-not $busy) {
            Write-Host 'Claude yaziyor...'
            $before = Get-Snapshot $windows
        }
        $busy = $true
        $quiet = 0
    } elseif ($busy -and $names.Count -gt 0) {
        $quiet++
        if ($quiet -ge 3) {
            function Get-Snapshot($windows) {
    $c = @{ code = 0; video = 0; image = 0; file = 0; picture = 0; links = 0 }
    foreach ($w in $windows) {
        try {
            foreach ($e in $w.FindAll('Descendants', [System.Windows.Automation.Condition]::TrueCondition)) {
                $n = $e.Current.Name
                $t = $e.Current.ControlType.ProgrammaticName
                if ($t -eq 'ControlType.Image' -or $t -eq 'ControlType.Document') { $c.picture++ }
                if ($t -eq 'ControlType.Hyperlink') { $c.links++ }
                if ($n -match 'copy code|kodu kopyala|\.(py|js|ts|html|css|java|cs|cpp|ps1|bat|sh)\b') { $c.code++ }
                if ($n -match '\.(mp4|mov|webm|gif)\b') { $c.video++ }
                if ($n -match '\.(png|jpe?g|svg|webp)\b') { $c.image++ }
                if ($n -match '\.(pdf|docx?|xlsx?|pptx?|csv|zip|txt|md)\b') { $c.file++ }
            }
        } catch { }
    }
    return $c
}

function Get-Kind($old, $new) {
    if ($new.video -gt $old.video) { return 'video' }
    if ($new.code -gt $old.code) { return 'code' }
    if ($new.picture -gt $old.picture -or $new.image -gt $old.image) { return 'image' }
    if ($new.file -gt $old.file) { return 'file' }
    if ($new.links - $old.links -ge 3) { return 'search' }
    return 'message'
}

$before = $null
$busy = $false
            Start-Sleep -Milliseconds 1000
            $kind = Get-Kind $before (Get-Snapshot $windows)
            Write-Host "Bitti! ($kind)"
            try {
                Invoke-RestMethod 'http://127.0.0.1:47821/event' -Method Post `
                    -Headers @{ 'X-Claude-Buddy' = '1' } `
                    -Body (@{ type = 'done'; source = 'claude-desktop'; kind = $kind } | ConvertTo-Json) | Out-Null
            } catch { Write-Host 'Claude Buddy acik degil.' }
        }
    }
    Start-Sleep -Milliseconds 500
}
