// Health check script for Next.js application
const http = require('http');

const options = {
  hostname: 'localhost',
  port: 3000,
  path: '/api/health',
  method: 'GET',
  timeout: 5000
};

const req = http.request(options, (res) => {
  console.log(`Health check status: ${res.statusCode}`);
  
  if (res.statusCode === 200) {
    process.exit(0); // Healthy
  } else {
    process.exit(1); // Unhealthy
  }
});

req.on('error', (error) => {
  console.error(`Health check failed: ${error.message}`);
  process.exit(1); // Unhealthy
});

req.on('timeout', () => {
  console.error('Health check timed out');
  req.abort();
  process.exit(1); // Unhealthy
});

req.end();