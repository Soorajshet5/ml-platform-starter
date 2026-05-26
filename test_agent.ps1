$base = "http://localhost:8000"
$headers = @{"Content-Type"="application/json"}
$passed = 0
$failed = 0

function Test-Endpoint {
    param($name, $method, $url, $body, $expectedStatus, $expectedKey)
    try {
        if ($method -eq "GET") {
            $response = Invoke-WebRequest -Uri $url -Method GET
        } else {
            $response = Invoke-WebRequest -Uri $url -Method POST -Headers $headers -Body $body
        }
        $json = $response.Content | ConvertFrom-Json
        if ($response.StatusCode -eq $expectedStatus -and $json.$expectedKey) {
            Write-Host "PASS  $name" -ForegroundColor Green
            $global:passed++
        } else {
            Write-Host "FAIL  $name (missing key: $expectedKey)" -ForegroundColor Red
            $global:failed++
        }
    } catch {
        Write-Host "FAIL  $name - $($_.Exception.Message)" -ForegroundColor Red
        $global:failed++
    }
}

Write-Host "`n===== ML Platform Test Suite =====" -ForegroundColor Cyan

# Health checks
Test-Endpoint "GET /  returns status ok"      "GET"  "$base/"       $null  200 "status"
Test-Endpoint "GET /health returns healthy"   "GET"  "$base/health" $null  200 "status"

# Agent - math
Test-Endpoint "Agent: simple multiply"        "POST" "$base/agent/run" '{"message":"What is 12 * 12?"}' 200 "response"
Test-Endpoint "Agent: addition"               "POST" "$base/agent/run" '{"message":"What is 100 + 250?"}' 200 "response"
Test-Endpoint "Agent: complex expression"     "POST" "$base/agent/run" '{"message":"Calculate 15% of 8000"}' 200 "response"

# Agent - summarize
Test-Endpoint "Agent: summarize news"         "POST" "$base/agent/run" '{"message":"Summarize this: Nifty50 rose 200 points today driven by banking and IT stocks. FIIs bought shares worth 1500 crore while DIIs were sellers."}' 200 "response"
Test-Endpoint "Agent: summarize long text"    "POST" "$base/agent/run" '{"message":"Summarize: Inflation in India rose to 6.2% in April driven by food prices. The RBI kept interest rates unchanged at 6.5%. Markets reacted negatively with Sensex falling 400 points. Economists expect rate cuts only in Q3 2025."}' 200 "response"

# Agent - general knowledge (no tool)
Test-Endpoint "Agent: general question"       "POST" "$base/agent/run" '{"message":"What is machine learning?"}' 200 "response"
Test-Endpoint "Agent: stock question"         "POST" "$base/agent/run" '{"message":"What is the difference between Nifty and Sensex?"}' 200 "response"

# Edge cases
Test-Endpoint "Agent: empty-ish message"      "POST" "$base/agent/run" '{"message":"hi"}' 200 "response"

Write-Host "`n===== Results =====" -ForegroundColor Cyan
Write-Host "Passed: $passed" -ForegroundColor Green
Write-Host "Failed: $failed" -ForegroundColor Red
Write-Host "Total:  $($passed + $failed)"
