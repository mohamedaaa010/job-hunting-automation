#!/bin/bash
# start_services.sh
# Run this ON THE ORACLE SERVER: bash ~/job_hunt/start_services.sh
# Starts all 5 Python Flask services as background processes.

cd /home/ubuntu/job_hunt

# Load .env into environment
set -a
source .env
set +a

# Fix playwright PATH
export PATH=$PATH:/home/ubuntu/.local/bin

echo "🔍 Checking Python and Playwright..."
python3 --version
which playwright && echo "✅ playwright found" || echo "⚠️  playwright not on PATH"

echo ""
echo "🛑 Stopping any existing service processes..."
pkill -f scraper_service.py   2>/dev/null
pkill -f parser_service.py    2>/dev/null
pkill -f scorer_service.py    2>/dev/null
pkill -f generator_service.py 2>/dev/null
pkill -f telegram_service.py  2>/dev/null
sleep 2

echo ""
echo "🚀 Starting services (from src/services/)..."

cd src/services

# Scraper Service (port 5001)
nohup python3 scraper_service.py > ../../data/logs/scraper.log 2>&1 &
echo "  ✅ scraper_service started (PID: $!)"

# Parser Service (port 5002)
nohup python3 parser_service.py > ../../data/logs/parser.log 2>&1 &
echo "  ✅ parser_service started (PID: $!)"

# Scorer Service (port 5003)
nohup python3 scorer_service.py > ../../data/logs/scorer.log 2>&1 &
echo "  ✅ scorer_service started (PID: $!)"

# Generator Service (port 5004)
nohup python3 generator_service.py > ../../data/logs/generator.log 2>&1 &
echo "  ✅ generator_service started (PID: $!)"

# Telegram Service (port 5005)
nohup python3 telegram_service.py > ../../data/logs/telegram.log 2>&1 &
echo "  ✅ telegram_service started (PID: $!)"

echo ""
echo "⏳ Waiting 8 seconds for services to initialize..."
sleep 8

echo ""
echo "📊 Health check..."
for PORT in 5001 5002 5003 5004 5005; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" "http://localhost:$PORT/health" 2>/dev/null)
  if [ "$STATUS" = "200" ]; then
    echo "  ✅ Port $PORT — healthy"
  else
    echo "  ⚠️  Port $PORT — status: $STATUS"
    echo "      Check log: tail /home/ubuntu/job_hunt/data/logs/$(ls /home/ubuntu/job_hunt/data/logs/ | grep -v parser | grep -v scorer | grep -v generator | grep -v telegram | head -1)"
  fi
done

echo ""
echo "🎉 All services launched!"
echo ""
echo "Useful commands:"
echo "  tail -f ~/job_hunt/data/logs/scraper.log"
echo "  ps aux | grep service | grep -v grep"
echo "  curl http://localhost:5001/health"
