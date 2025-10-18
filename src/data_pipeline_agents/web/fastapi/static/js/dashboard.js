// Enhanced Dashboard JavaScript
class DashboardManager {
    constructor() {
        this.currentTab = 'overview';
        this.authToken = localStorage.getItem('auth_token');
        this.currentUser = localStorage.getItem('current_user');
        this.refreshInterval = null;
        this.wsConnection = null;
        this.API_BASE = 'http://localhost:8000/api/v1';
        
        this.init();
    }
    
    init() {
        if (this.authToken && this.currentUser) {
            this.showDashboard();
            this.initWebSocket();
        } else {
            this.showLogin();
        }
    }
    
    // WebSocket connection for real-time updates
    initWebSocket() {
        try {
            this.wsConnection = new WebSocket(`ws://localhost:8000/ws?token=${this.authToken}`);
            
            this.wsConnection.onopen = () => {
                console.log('WebSocket connected');
                this.updateConnectionStatus(true);
            };
            
            this.wsConnection.onmessage = (event) => {
                const data = JSON.parse(event.data);
                this.handleRealtimeUpdate(data);
            };
            
            this.wsConnection.onclose = () => {
                console.log('WebSocket disconnected');
                this.updateConnectionStatus(false);
                // Attempt to reconnect after 5 seconds
                setTimeout(() => this.initWebSocket(), 5000);
            };
            
            this.wsConnection.onerror = (error) => {
                console.error('WebSocket error:', error);
                this.updateConnectionStatus(false);
            };
        } catch (error) {
            console.error('Failed to initialize WebSocket:', error);
        }
    }
    
    updateConnectionStatus(connected) {
        const indicator = document.querySelector('.real-time-indicator');
        if (indicator) {
            indicator.style.backgroundColor = connected ? 'var(--success-color)' : 'var(--danger-color)';
        }
    }
    
    handleRealtimeUpdate(data) {
        switch (data.type) {
            case 'workflow_status_changed':
                this.handleWorkflowStatusUpdate(data);
                break;
            case 'agent_status_changed':
                this.handleAgentStatusUpdate(data);
                break;
            case 'system_metrics_update':
                this.handleSystemMetricsUpdate(data);
                break;
            default:
                console.log('Unknown real-time update:', data);
        }
    }
    
    handleWorkflowStatusUpdate(data) {
        if (this.currentTab === 'workflows' || this.currentTab === 'overview') {
            this.refreshCurrentTabData();
        }
        
        // Show notification
        this.showNotification(`Workflow ${data.workflow_id} status changed to ${data.status}`, 'info');
    }
    
    handleAgentStatusUpdate(data) {
        if (this.currentTab === 'agents' || this.currentTab === 'overview') {
            this.refreshCurrentTabData();
        }
    }
    
    handleSystemMetricsUpdate(data) {
        if (this.currentTab === 'overview' || this.currentTab === 'monitoring') {
            this.updateMetricsDisplay(data.metrics);
        }
    }
    
    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        notification.style.cssText = 'top: 70px; right: 20px; z-index: 1050; min-width: 300px;';
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }
    
    // Enhanced data loading with error handling
    async apiRequest(endpoint, options = {}) {
        const defaultOptions = {
            headers: {
                'Authorization': `Bearer ${this.authToken}`,
                'Content-Type': 'application/json'
            }
        };
        
        const finalOptions = { ...defaultOptions, ...options };
        
        try {
            const response = await fetch(`${this.API_BASE}${endpoint}`, finalOptions);
            
            if (response.status === 401) {
                this.logout();
                return null;
            }
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API request failed:', error);
            this.showNotification(`API Error: ${error.message}`, 'danger');
            return null;
        }
    }
    
    // Enhanced workflow creation modal
    showCreateWorkflowModal() {
        const modalHtml = `
            <div class="modal fade" id="createWorkflowModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">Create New Workflow</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <form id="createWorkflowForm">
                                <div class="mb-3">
                                    <label for="workflowName" class="form-label">Workflow Name</label>
                                    <input type="text" class="form-control" id="workflowName" required>
                                </div>
                                <div class="mb-3">
                                    <label for="workflowDescription" class="form-label">Description</label>
                                    <textarea class="form-control" id="workflowDescription" rows="3"></textarea>
                                </div>
                                <div class="mb-3">
                                    <label for="workflowTags" class="form-label">Tags (comma-separated)</label>
                                    <input type="text" class="form-control" id="workflowTags" placeholder="data-processing, analysis">
                                </div>
                                <div class="mb-3">
                                    <label for="workflowTasks" class="form-label">Tasks Configuration</label>
                                    <textarea class="form-control" id="workflowTasks" rows="10" placeholder='[
    {
        "agent_type": "data_analyst",
        "parameters": {
            "query": "SELECT * FROM sales_data WHERE date >= '2024-01-01'"
        }
    }
]'></textarea>
                                    <div class="form-text">Enter tasks as JSON array</div>
                                </div>
                            </form>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                            <button type="button" class="btn btn-primary" onclick="dashboardManager.createWorkflow()">Create Workflow</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if any
        const existingModal = document.getElementById('createWorkflowModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('createWorkflowModal'));
        modal.show();
    }
    
    async createWorkflow() {
        const form = document.getElementById('createWorkflowForm');
        const formData = new FormData(form);
        
        try {
            const tasks = JSON.parse(document.getElementById('workflowTasks').value);
            const tags = document.getElementById('workflowTags').value
                .split(',')
                .map(tag => tag.trim())
                .filter(tag => tag.length > 0);
            
            const workflowData = {
                name: document.getElementById('workflowName').value,
                description: document.getElementById('workflowDescription').value,
                tags: tags,
                tasks: tasks
            };
            
            const result = await this.apiRequest('/workflows', {
                method: 'POST',
                body: JSON.stringify(workflowData)
            });
            
            if (result) {
                bootstrap.Modal.getInstance(document.getElementById('createWorkflowModal')).hide();
                this.showNotification('Workflow created successfully', 'success');
                if (this.currentTab === 'workflows') {
                    this.refreshWorkflows();
                }
            }
        } catch (error) {
            this.showNotification(`Invalid JSON in tasks: ${error.message}`, 'danger');
        }
    }
    
    // Enhanced workflow details modal
    async viewWorkflow(workflowId) {
        const workflow = await this.apiRequest(`/workflows/${workflowId}`);
        if (!workflow) return;
        
        const modalHtml = `
            <div class="modal fade" id="viewWorkflowModal" tabindex="-1">
                <div class="modal-dialog modal-xl">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">Workflow Details: ${workflow.name}</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="row">
                                <div class="col-md-6">
                                    <h6>Basic Information</h6>
                                    <table class="table table-sm">
                                        <tr><td><strong>ID:</strong></td><td>${workflow.workflow_id}</td></tr>
                                        <tr><td><strong>Status:</strong></td><td><span class="status-badge status-${workflow.status}">${workflow.status}</span></td></tr>
                                        <tr><td><strong>Created:</strong></td><td>${new Date(workflow.created_at).toLocaleString()}</td></tr>
                                        <tr><td><strong>Creator:</strong></td><td>${workflow.created_by}</td></tr>
                                        <tr><td><strong>Task Count:</strong></td><td>${workflow.task_count}</td></tr>
                                    </table>
                                </div>
                                <div class="col-md-6">
                                    <h6>Execution Details</h6>
                                    <table class="table table-sm">
                                        <tr><td><strong>Execution Time:</strong></td><td>${workflow.execution_time ? workflow.execution_time.toFixed(2) + 's' : 'N/A'}</td></tr>
                                        <tr><td><strong>Last Updated:</strong></td><td>${workflow.updated_at ? new Date(workflow.updated_at).toLocaleString() : 'N/A'}</td></tr>
                                    </table>
                                </div>
                            </div>
                            
                            ${workflow.tags.length > 0 ? `
                                <div class="mb-3">
                                    <h6>Tags</h6>
                                    ${workflow.tags.map(tag => `<span class="badge bg-secondary me-1">${tag}</span>`).join('')}
                                </div>
                            ` : ''}
                            
                            <div class="mb-3">
                                <h6>Description</h6>
                                <p>${workflow.description || 'No description provided'}</p>
                            </div>
                            
                            <div class="mb-3">
                                <h6>Tasks</h6>
                                <div class="table-responsive">
                                    <table class="table table-striped">
                                        <thead>
                                            <tr>
                                                <th>Task ID</th>
                                                <th>Agent Type</th>
                                                <th>Status</th>
                                                <th>Started</th>
                                                <th>Completed</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            ${workflow.tasks.map(task => `
                                                <tr>
                                                    <td>${task.task_id}</td>
                                                    <td><span class="badge bg-info">${task.agent_type}</span></td>
                                                    <td><span class="status-badge status-${task.status}">${task.status}</span></td>
                                                    <td>${task.started_at ? new Date(task.started_at).toLocaleString() : '-'}</td>
                                                    <td>${task.completed_at ? new Date(task.completed_at).toLocaleString() : '-'}</td>
                                                </tr>
                                            `).join('')}
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                            
                            ${workflow.results ? `
                                <div class="mb-3">
                                    <h6>Results</h6>
                                    <pre class="bg-light p-3"><code>${JSON.stringify(workflow.results, null, 2)}</code></pre>
                                </div>
                            ` : ''}
                        </div>
                        <div class="modal-footer">
                            ${workflow.status === 'pending' ? `
                                <button type="button" class="btn btn-success" onclick="dashboardManager.executeWorkflow('${workflow.workflow_id}')">
                                    <i class="fas fa-play me-2"></i>Execute
                                </button>
                            ` : ''}
                            ${workflow.status === 'running' ? `
                                <button type="button" class="btn btn-warning" onclick="dashboardManager.cancelWorkflow('${workflow.workflow_id}')">
                                    <i class="fas fa-stop me-2"></i>Cancel
                                </button>
                            ` : ''}
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if any
        const existingModal = document.getElementById('viewWorkflowModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('viewWorkflowModal'));
        modal.show();
    }
    
    // Enhanced template usage
    async useTemplate(templateName) {
        const template = await this.apiRequest(`/templates/${templateName}`);
        if (!template) return;
        
        const modalHtml = `
            <div class="modal fade" id="useTemplateModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">Use Template: ${template.name}</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <p class="text-muted">${template.description}</p>
                            
                            <form id="useTemplateForm">
                                <div class="mb-3">
                                    <label for="templateWorkflowName" class="form-label">Workflow Name</label>
                                    <input type="text" class="form-control" id="templateWorkflowName" value="${template.name} - ${new Date().toLocaleDateString()}" required>
                                </div>
                                
                                ${template.parameters.map(param => `
                                    <div class="mb-3">
                                        <label for="param_${param}" class="form-label">${param}</label>
                                        <input type="text" class="form-control" id="param_${param}" required>
                                    </div>
                                `).join('')}
                            </form>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                            <button type="button" class="btn btn-primary" onclick="dashboardManager.createWorkflowFromTemplate('${templateName}')">Create Workflow</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if any
        const existingModal = document.getElementById('useTemplateModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('useTemplateModal'));
        modal.show();
    }
    
    async createWorkflowFromTemplate(templateName) {
        const template = await this.apiRequest(`/templates/${templateName}`);
        if (!template) return;
        
        const parameters = {};
        template.parameters.forEach(param => {
            parameters[param] = document.getElementById(`param_${param}`).value;
        });
        
        const workflowData = {
            name: document.getElementById('templateWorkflowName').value,
            template_name: templateName,
            parameters: parameters
        };
        
        const result = await this.apiRequest('/workflows/from-template', {
            method: 'POST',
            body: JSON.stringify(workflowData)
        });
        
        if (result) {
            bootstrap.Modal.getInstance(document.getElementById('useTemplateModal')).hide();
            this.showNotification('Workflow created from template successfully', 'success');
            if (this.currentTab === 'workflows') {
                this.refreshWorkflows();
            }
        }
    }
    
    // Enhanced filtering
    filterWorkflows() {
        const statusFilter = document.getElementById('statusFilter').value;
        const tagFilter = document.getElementById('tagFilter').value.toLowerCase();
        const searchFilter = document.getElementById('searchFilter').value.toLowerCase();
        
        const workflowCards = document.querySelectorAll('#workflowsList .workflow-card');
        
        workflowCards.forEach(card => {
            const cardText = card.textContent.toLowerCase();
            const statusBadge = card.querySelector('.status-badge');
            const status = statusBadge ? statusBadge.textContent.toLowerCase() : '';
            
            const matchesStatus = !statusFilter || status === statusFilter;
            const matchesTag = !tagFilter || cardText.includes(tagFilter);
            const matchesSearch = !searchFilter || cardText.includes(searchFilter);
            
            if (matchesStatus && matchesTag && matchesSearch) {
                card.style.display = 'block';
            } else {
                card.style.display = 'none';
            }
        });
    }
    
    refreshCurrentTabData() {
        switch(this.currentTab) {
            case 'overview':
                this.refreshData();
                break;
            case 'workflows':
                this.refreshWorkflows();
                break;
            case 'agents':
                this.refreshAgents();
                break;
            case 'templates':
                this.refreshTemplates();
                break;
            case 'monitoring':
                this.refreshMonitoring();
                break;
        }
    }
    
    logout() {
        localStorage.removeItem('auth_token');
        localStorage.removeItem('current_user');
        this.authToken = null;
        this.currentUser = null;
        
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
        }
        
        if (this.wsConnection) {
            this.wsConnection.close();
        }
        
        this.showLogin();
    }
    
    showLogin() {
        document.getElementById('loginScreen').classList.remove('d-none');
        document.getElementById('dashboardScreen').classList.add('d-none');
    }
    
    showDashboard() {
        document.getElementById('loginScreen').classList.add('d-none');
        document.getElementById('dashboardScreen').classList.remove('d-none');
        
        document.getElementById('currentUser').textContent = this.currentUser;
        
        // Load initial data
        this.refreshData();
        
        // Set up auto-refresh
        this.refreshInterval = setInterval(() => this.refreshData(), 30000);
    }
    
    // Placeholder methods for API integration
    async refreshData() {
        // Implementation would depend on actual API
        console.log('Refreshing overview data...');
    }
    
    async refreshWorkflows() {
        // Implementation would depend on actual API
        console.log('Refreshing workflows...');
    }
    
    async refreshAgents() {
        // Implementation would depend on actual API
        console.log('Refreshing agents...');
    }
    
    async refreshTemplates() {
        // Implementation would depend on actual API
        console.log('Refreshing templates...');
    }
    
    async refreshMonitoring() {
        // Implementation would depend on actual API
        console.log('Refreshing monitoring data...');
    }
    
    async executeWorkflow(workflowId) {
        const result = await this.apiRequest(`/workflows/${workflowId}/execute`, { method: 'POST' });
        if (result) {
            this.showNotification('Workflow execution started', 'success');
            this.refreshCurrentTabData();
        }
    }
    
    async cancelWorkflow(workflowId) {
        const result = await this.apiRequest(`/workflows/${workflowId}/cancel`, { method: 'POST' });
        if (result) {
            this.showNotification('Workflow cancelled', 'warning');
            this.refreshCurrentTabData();
        }
    }
}

// Initialize dashboard when DOM is loaded
let dashboardManager;
document.addEventListener('DOMContentLoaded', function() {
    dashboardManager = new DashboardManager();
});

// Global functions for onclick handlers
function showTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.add('d-none');
    });
    
    // Remove active class from all nav links
    document.querySelectorAll('.sidebar .nav-link').forEach(link => {
        link.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName + 'Tab').classList.remove('d-none');
    
    // Add active class to clicked nav link
    event.target.classList.add('active');
    
    dashboardManager.currentTab = tabName;
    dashboardManager.refreshCurrentTabData();
}

function refreshData() {
    dashboardManager.refreshData();
}

function logout() {
    dashboardManager.logout();
}

// Login form handling
document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async function(event) {
            event.preventDefault();
            
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            
            try {
                const response = await fetch(`${dashboardManager.API_BASE}/auth/login`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ username, password })
                });
                
                if (response.ok) {
                    const data = await response.json();
                    dashboardManager.authToken = data.access_token;
                    dashboardManager.currentUser = data.username;
                    
                    localStorage.setItem('auth_token', dashboardManager.authToken);
                    localStorage.setItem('current_user', dashboardManager.currentUser);
                    
                    dashboardManager.showDashboard();
                    dashboardManager.initWebSocket();
                } else {
                    const error = await response.json();
                    const errorDiv = document.getElementById('loginError');
                    errorDiv.textContent = error.detail || 'Login failed';
                    errorDiv.classList.remove('d-none');
                }
            } catch (error) {
                const errorDiv = document.getElementById('loginError');
                errorDiv.textContent = 'Connection error. Please check if the API server is running.';
                errorDiv.classList.remove('d-none');
            }
        });
    }
});