# Experimental: watches the Claude desktop app for its Stop button and tells
# Claude Buddy when it disappears. Reads button names only.
# Run with -Goster to print what it sees.
param([switch]$Goster)

Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$buttons = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
    [System.Windows.Automation.ControlType]::Button)

$busy = $false
$quiet = 0
$last = ''
Write-Host 'Izleniyor... Durdurmak icin Ctrl+C.'

while ($true) {
    $names = @()
    foreach ($p in Get-Process claude -ErrorAction SilentlyContinue |
             Where-Object { $_.MainWindowHandle -ne 0 }) {
        try {
            $window = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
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
        if (-not $busy) { Write-Host 'Claude yaziyor...' }
        $busy = $true
        $quiet = 0
    } elseif ($busy -and $names.Count -gt 0) {
        $quiet++
        if ($quiet -ge 3) {
            $busy = $false
            Write-Host 'Bitti!'
            try {
                Invoke-RestMethod 'http://127.0.0.1:47821/event' -Method Post `
                    -Headers @{ 'X-Claude-Buddy' = '1' } `
                    -Body '{"type":"done","source":"claude-desktop"}' | Out-Null
            } catch { Write-Host 'Claude Buddy acik degil.' }
        }
    }
    Start-Sleep -Milliseconds 500
}
