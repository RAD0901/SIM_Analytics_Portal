// Test API connection using 127.0.0.1 instead of localhost
console.log('Testing API connection with 127.0.0.1...');

fetch('http://127.0.0.1:8000/api/analysis/dashboard')
  .then(response => {
    console.log('Response status:', response.status);
    return response.json();
  })
  .then(data => {
    console.log('API Response:', data);
    console.log('✅ API connection successful!');
  })
  .catch(error => {
    console.error('❌ API connection failed:', error);
  });
