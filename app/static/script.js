const API_BASE = ''; // relative path, since FastAPI serves at root

async function uploadFile() {
    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];
    if (!file) {
        alert('Please select a file');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    document.getElementById('uploadResult').innerHTML = 'Uploading...';

    try {
        const response = await fetch('/upload/', {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        if (response.ok) {
            document.getElementById('uploadResult').innerHTML = 
                `<p style="color:green">Success! File ID: ${result.file_id}, Transactions: ${result.transactions_loaded}</p>`;
        } else {
            document.getElementById('uploadResult').innerHTML = 
                `<p style="color:red">Error: ${result.detail || 'Unknown error'}</p>`;
        }
    } catch (error) {
        document.getElementById('uploadResult').innerHTML = 
            `<p style="color:red">Network error: ${error.message}</p>`;
    }
}

async function loadOverallSummary() {
    try {
        const response = await fetch('/summary/overall');
        const data = await response.json();
        let html = '<table><tr><th>Metric</th><th>Value</th></tr>';
        html += `<tr><td>Total Files Processed</td><td>${data.total_files_processed}</td></tr>`;
        html += `<tr><td>Total Transactions</td><td>${data.total_transactions}</td></tr>`;
        html += `<tr><td>Total Amount</td><td>${data.total_amount.toFixed(2)}</td></tr>`;
        html += `<tr><td>Average Amount</td><td>${data.average_amount_per_transaction.toFixed(2)}</td></tr>`;
        html += `<tr><td>Unique Customers</td><td>${data.unique_customers}</td></tr>`;
        html += `<tr><td>Unique Merchants</td><td>${data.unique_merchants}</td></tr>`;
        html += '</table>';

        if (data.top_categories.length > 0) {
            html += '<h3>Top Categories</h3><table><tr><th>Category</th><th>Count</th></tr>';
            data.top_categories.forEach(cat => {
                html += `<tr><td>${cat.category}</td><td>${cat.count}</td></tr>`;
            });
            html += '</table>';
        }
        document.getElementById('overallSummary').innerHTML = html;
    } catch (error) {
        document.getElementById('overallSummary').innerHTML = `<p style="color:red">Error: ${error.message}</p>`;
    }
}

async function loadFileSummary() {
    const fileId = document.getElementById('fileId').value.trim();
    if (!fileId) {
        alert('Enter a file ID');
        return;
    }
    try {
        const response = await fetch(`/summary/file/${fileId}`);
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || 'Not found');
        }
        const data = await response.json();
        let html = '<table><tr><th>Metric</th><th>Value</th></tr>';
        html += `<tr><td>File ID</td><td>${data.file_id}</td></tr>`;
        html += `<tr><td>File Name</td><td>${data.file_name}</td></tr>`;
        html += `<tr><td>Processed At</td><td>${new Date(data.processed_at).toLocaleString()}</td></tr>`;
        html += `<tr><td>Record Count</td><td>${data.record_count}</td></tr>`;
        html += `<tr><td>Total Amount</td><td>${data.total_amount.toFixed(2)}</td></tr>`;
        html += `<tr><td>Average Amount</td><td>${data.average_amount.toFixed(2)}</td></tr>`;
        html += `<tr><td>Unique Customers</td><td>${data.unique_customers}</td></tr>`;
        html += `<tr><td>Unique Merchants</td><td>${data.unique_merchants}</td></tr>`;
        html += '</table>';
        document.getElementById('fileSummary').innerHTML = html;
    } catch (error) {
        document.getElementById('fileSummary').innerHTML = `<p style="color:red">Error: ${error.message}</p>`;
    }
}