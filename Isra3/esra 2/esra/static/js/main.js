document.addEventListener('DOMContentLoaded', () => {
    console.log('MEC Lost & Found Frontend Ready.');

    // ==========================================
    // 1. Interactive File Upload Image Preview
    // ==========================================
    const imageInput = document.getElementById('itemImage');
    const dropZone = document.querySelector('.file-drop-zone');

    if (imageInput && dropZone) {
        // Handle click selection
        imageInput.addEventListener('change', function() {
            handleFile(this.files[0]);
        });

        // Drag & drop styling handlers
        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                dropZone.style.borderColor = '#F97316';
                dropZone.style.background = 'rgba(234, 88, 12, 0.05)';
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, (e) => {
                e.preventDefault();
                dropZone.style.borderColor = 'rgba(255, 255, 255, 0.08)';
                dropZone.style.background = 'rgba(255, 255, 255, 0.01)';
            }, false);
        });

        // Handle drop events
        dropZone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            imageInput.files = files;
            handleFile(files[0]);
        });

        function handleFile(file) {
            if (file) {
                if (!file.type.startsWith('image/')) {
                    alert('Error: Only image files (JPG, PNG, etc) are supported.');
                    imageInput.value = ''; // Reset file
                    return;
                }
                
                // Size validation (5MB limit)
                if (file.size > 5 * 1024 * 1024) {
                    alert('Error: File exceeds the 5MB size limit.');
                    imageInput.value = '';
                    return;
                }

                // Update the text UI
                const icon = dropZone.querySelector('i');
                const textSpan = dropZone.querySelector('span');
                
                icon.className = 'fas fa-check-circle';
                icon.style.color = '#10B981';
                textSpan.innerHTML = `Selected: <strong>${file.name}</strong>`;
                dropZone.style.borderColor = '#10B981';
                dropZone.style.background = 'rgba(16, 185, 129, 0.05)';
            }
        }
    }

    // ==========================================
    // 2. Dashboard Async Status Update
    // ==========================================
    const statusDropdowns = document.querySelectorAll('.status-select');

    statusDropdowns.forEach(dropdown => {
        dropdown.addEventListener('change', function() {
            const itemId = this.getAttribute('data-id');
            const newStatus = this.value;
            const originalVal = this.getAttribute('data-current');

            // Soft visual loading
            this.style.opacity = '0.5';

            // Perform AJAX POST via Fetch to update status
            fetch(`/update-status/${itemId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ status: newStatus })
            })
            .then(response => response.json())
            .then(data => {
                this.style.opacity = '1';
                if (data.success) {
                    this.setAttribute('data-current', newStatus);
                    
                    // Notify visually
                    showToast('Status updated successfully!', 'success');
                    
                    // Refresh page minor delay to update statistics instantly
                    setTimeout(() => {
                        window.location.reload();
                    }, 1200);
                } else {
                    alert('Failed to update: ' + (data.error || 'Unknown error'));
                    this.value = originalVal;
                }
            })
            .catch(error => {
                console.error('Error during status update:', error);
                this.style.opacity = '1';
                this.value = originalVal;
                alert('Error: Could not reach backend server.');
            });
        });
    });

    // Helper: Toast Notification System
    function showToast(message, type = 'success') {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.style.position = 'fixed';
            container.style.bottom = '20px';
            container.style.right = '20px';
            container.style.zIndex = '9999';
            document.body.appendChild(container);
        }

        const toast = document.createElement('div');
        toast.innerHTML = `<i class="fas fa-check-circle"></i> ${message}`;
        toast.style.background = '#10B981';
        toast.style.color = 'white';
        toast.style.padding = '12px 24px';
        toast.style.borderRadius = '8px';
        toast.style.marginBottom = '10px';
        toast.style.boxShadow = '0 10px 25px rgba(0,0,0,0.3)';
        toast.style.fontWeight = '600';
        toast.style.fontSize = '0.9rem';
        toast.style.display = 'flex';
        toast.style.alignItems = 'center';
        toast.style.gap = '10px';
        toast.style.animation = 'slideIn 0.3s ease forwards';
        
        // Inject basic keyframes if missing
        if (!document.getElementById('toast-styles')) {
            const style = document.createElement('style');
            style.id = 'toast-styles';
            style.innerHTML = `
                @keyframes slideIn {
                    from { transform: translateX(100%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
            `;
            document.head.appendChild(style);
        }

        container.appendChild(toast);
        
        // Auto remove
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transition = 'opacity 0.5s ease';
            setTimeout(() => toast.remove(), 500);
        }, 3000);
    }
});
