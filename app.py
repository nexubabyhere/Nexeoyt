"""
Nexeo YouTube Downloader - Flask Version
Compatible with Pydroid 3 and Vercel
Run with: python nexeo.py
"""

from flask import Flask, request, jsonify, send_file, render_template_string
import yt_dlp
import re
import urllib.request
import os

app = Flask(__name__)

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes">
    <title>Nexeo YT Downloader</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
            min-height: 100vh;
            color: #fff;
        }

        /* Loading Screen */
        .loader-screen {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: #0a0a1a;
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 9999;
            transition: opacity 0.5s;
        }

        .loader-screen.hide {
            opacity: 0;
            visibility: hidden;
        }

        .loader-content {
            text-align: center;
        }

        .yt-icon-loader {
            font-size: 80px;
            color: #ff0000;
            animation: bounce 1s ease-in-out infinite;
        }

        @keyframes bounce {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-20px); }
        }

        .loader-text {
            margin-top: 20px;
            font-size: 24px;
            font-weight: bold;
            color: #fff;
        }

        .loader-progress {
            width: 200px;
            height: 4px;
            background: rgba(255,255,255,0.2);
            border-radius: 4px;
            margin: 20px auto;
            overflow: hidden;
        }

        .loader-progress-bar {
            width: 0%;
            height: 100%;
            background: #ff0000;
            animation: progress 1.5s ease-in-out infinite;
        }

        @keyframes progress {
            0% { width: 0%; }
            50% { width: 100%; }
            100% { width: 0%; }
        }

        /* Sidebar */
        .sidebar {
            position: fixed;
            top: 0;
            left: -280px;
            width: 280px;
            height: 100%;
            background: rgba(20, 20, 40, 0.98);
            backdrop-filter: blur(10px);
            z-index: 1000;
            transition: left 0.3s;
            padding: 20px;
            border-right: 1px solid rgba(255,255,255,0.1);
        }

        .sidebar.open {
            left: 0;
        }

        .sidebar-header {
            font-size: 24px;
            font-weight: bold;
            text-align: center;
            padding: 20px 0;
            border-bottom: 1px solid rgba(255,255,255,0.2);
            margin-bottom: 20px;
        }

        .sidebar-header i {
            color: #ff0000;
            margin-right: 10px;
        }

        .sidebar-item {
            display: flex;
            align-items: center;
            padding: 15px;
            margin: 10px 0;
            border-radius: 12px;
            cursor: pointer;
            transition: background 0.2s;
            color: #ddd;
        }

        .sidebar-item:hover {
            background: rgba(255,255,255,0.1);
            color: #fff;
        }

        .sidebar-item i {
            width: 30px;
            font-size: 18px;
            margin-right: 15px;
        }

        .close-sidebar {
            position: absolute;
            top: 20px;
            right: 20px;
            font-size: 20px;
            cursor: pointer;
        }

        .overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            z-index: 999;
            display: none;
        }

        .overlay.show {
            display: block;
        }

        /* Container */
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        /* Top Bar */
        .top-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 0;
            margin-bottom: 30px;
        }

        .menu-btn {
            background: rgba(255,255,255,0.1);
            border: none;
            color: white;
            font-size: 24px;
            padding: 12px 18px;
            border-radius: 12px;
            cursor: pointer;
        }

        .logo {
            font-size: 24px;
            font-weight: bold;
        }

        .logo i {
            color: #ff0000;
            margin-right: 8px;
        }

        /* Search Box */
        .search-card {
            background: rgba(255,255,255,0.1);
            border-radius: 50px;
            padding: 8px 8px 8px 25px;
            display: flex;
            gap: 15px;
            margin-bottom: 40px;
        }

        .search-card input {
            flex: 1;
            background: transparent;
            border: none;
            padding: 16px 20px;
            font-size: 16px;
            color: white;
            outline: none;
        }

        .search-card input::placeholder {
            color: rgba(255,255,255,0.5);
        }

        .search-card button {
            background: linear-gradient(135deg, #ff0000, #ff4d00);
            border: none;
            padding: 12px 28px;
            border-radius: 40px;
            color: white;
            font-weight: 600;
            cursor: pointer;
            font-size: 16px;
        }

        .search-card button i {
            margin-right: 8px;
        }

        /* Loading */
        .loading-indicator {
            text-align: center;
            padding: 50px;
            display: none;
        }

        .loading-spinner {
            width: 50px;
            height: 50px;
            border: 4px solid rgba(255,255,255,0.2);
            border-top-color: #ff0000;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        /* Results */
        .results {
            display: none;
        }

        /* Info Card */
        .info-card {
            background: rgba(255,255,255,0.1);
            border-radius: 24px;
            padding: 25px;
            margin-bottom: 30px;
            display: flex;
            gap: 25px;
            flex-wrap: wrap;
        }

        .thumbnail {
            width: 200px;
            border-radius: 16px;
            overflow: hidden;
        }

        .thumbnail img {
            width: 100%;
            height: auto;
        }

        .video-details {
            flex: 1;
        }

        .video-title {
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 12px;
        }

        .video-meta {
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
            margin-bottom: 15px;
            color: #ccc;
            font-size: 13px;
        }

        .video-meta i {
            margin-right: 6px;
            color: #ff0000;
        }

        /* Tabs */
        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }

        .tab {
            padding: 10px 24px;
            border-radius: 30px;
            cursor: pointer;
            background: rgba(255,255,255,0.1);
            color: #ccc;
            transition: all 0.2s;
        }

        .tab.active {
            background: linear-gradient(135deg, #ff0000, #ff4d00);
            color: white;
        }

        /* Formats Grid */
        .formats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 15px;
        }

        .format-card {
            background: rgba(255,255,255,0.08);
            border-radius: 16px;
            padding: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            transition: all 0.2s;
        }

        .format-card:hover {
            background: rgba(255,255,255,0.15);
            transform: translateY(-2px);
        }

        .format-quality {
            font-weight: 600;
            font-size: 15px;
            margin-bottom: 5px;
        }

        .format-quality i {
            margin-right: 6px;
        }

        .format-details {
            font-size: 11px;
            color: #aaa;
        }

        .download-btn {
            background: rgba(255,255,255,0.15);
            border: none;
            color: white;
            padding: 8px 16px;
            border-radius: 30px;
            cursor: pointer;
            font-size: 13px;
        }

        .download-btn:hover {
            background: #ff0000;
        }

        .download-btn i {
            margin-right: 6px;
        }

        .empty-state {
            text-align: center;
            padding: 50px;
            color: #aaa;
        }

        /* Toast */
        .toast {
            position: fixed;
            bottom: 30px;
            right: 30px;
            background: rgba(0,0,0,0.9);
            padding: 12px 24px;
            border-radius: 50px;
            display: flex;
            align-items: center;
            gap: 10px;
            z-index: 2000;
            transform: translateX(400px);
            transition: transform 0.3s;
            border-left: 3px solid #ff0000;
        }

        .toast.show {
            transform: translateX(0);
        }

        @media (max-width: 768px) {
            .container {
                padding: 15px;
            }
            .info-card {
                flex-direction: column;
                text-align: center;
            }
            .thumbnail {
                width: 100%;
                max-width: 250px;
                margin: 0 auto;
            }
            .formats-grid {
                grid-template-columns: 1fr;
            }
            .search-card {
                flex-direction: column;
                border-radius: 30px;
                padding: 15px;
            }
            .search-card button {
                width: 100%;
            }
        }
    </style>
</head>
<body>

<!-- Loading Screen -->
<div class="loader-screen" id="loaderScreen">
    <div class="loader-content">
        <i class="fab fa-youtube yt-icon-loader"></i>
        <div class="loader-text">NEXEO DOWNLOADER</div>
        <div class="loader-progress">
            <div class="loader-progress-bar"></div>
        </div>
        <div style="margin-top: 10px; font-size: 12px; opacity: 0.6;">Loading...</div>
    </div>
</div>

<!-- Toast -->
<div class="toast" id="toast">
    <i class="fas fa-check-circle" style="color: #4caf50;"></i>
    <span id="toastMsg">Ready</span>
</div>

<!-- Sidebar -->
<div class="sidebar" id="sidebar">
    <div class="close-sidebar" id="closeSidebarBtn">
        <i class="fas fa-times"></i>
    </div>
    <div class="sidebar-header">
        <i class="fab fa-youtube"></i> Nexeo
    </div>
    <div class="sidebar-item" id="homeLink">
        <i class="fas fa-home"></i> Home
    </div>
    <div class="sidebar-item" id="aboutLink">
        <i class="fas fa-info-circle"></i> About
    </div>
    <div class="sidebar-item" id="githubLink">
        <i class="fab fa-github"></i> GitHub
    </div>
</div>
<div class="overlay" id="overlay"></div>

<!-- Main Content -->
<div class="container">
    <div class="top-bar">
        <button class="menu-btn" id="menuBtn">
            <i class="fas fa-bars"></i>
        </button>
        <div class="logo">
            <i class="fab fa-youtube"></i> nexeoytdownloader
        </div>
        <div style="width: 50px;"></div>
    </div>

    <div class="search-card">
        <input type="text" id="urlInput" placeholder="Paste YouTube URL here... (e.g., https://youtube.com/watch?v=...)" />
        <button id="extractBtn">
            <i class="fas fa-download"></i> Extract
        </button>
    </div>

    <div class="loading-indicator" id="loadingIndicator">
        <div class="loading-spinner"></div>
        <div>Extracting video information...</div>
    </div>

    <div class="results" id="results">
        <div class="info-card" id="infoCard"></div>
        
        <div class="tabs">
            <div class="tab active" data-tab="video"><i class="fas fa-video"></i> Video + Audio</div>
            <div class="tab" data-tab="audio"><i class="fas fa-music"></i> Audio Only</div>
        </div>
        
        <div id="videoTab" class="formats-grid"></div>
        <div id="audioTab" class="formats-grid" style="display: none;"></div>
    </div>
</div>

<script>
    // Hide loader
    window.addEventListener('load', () => {
        setTimeout(() => {
            document.getElementById('loaderScreen').classList.add('hide');
        }, 1500);
    });

    function showToast(msg, isError) {
        const toast = document.getElementById('toast');
        const toastMsg = document.getElementById('toastMsg');
        const icon = toast.querySelector('i');
        toastMsg.textContent = msg;
        if (isError) {
            icon.className = 'fas fa-exclamation-circle';
            icon.style.color = '#ff0000';
        } else {
            icon.className = 'fas fa-check-circle';
            icon.style.color = '#4caf50';
        }
        toast.classList.add('show');
        setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    }

    // Sidebar
    const menuBtn = document.getElementById('menuBtn');
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('overlay');
    const closeSidebarBtn = document.getElementById('closeSidebarBtn');

    menuBtn.onclick = () => {
        sidebar.classList.add('open');
        overlay.classList.add('show');
    };
    closeSidebarBtn.onclick = () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('show');
    };
    overlay.onclick = () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('show');
    };
    document.getElementById('homeLink').onclick = () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('show');
        window.location.reload();
    };
    document.getElementById('aboutLink').onclick = () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('show');
        showToast('Nexeo YT Downloader - Download YouTube videos easily!');
    };
    document.getElementById('githubLink').onclick = () => {
        sidebar.classList.remove('open');
        overlay.classList.remove('show');
        window.open('https://github.com', '_blank');
    };

    // Tabs
    const tabs = document.querySelectorAll('.tab');
    const videoTab = document.getElementById('videoTab');
    const audioTab = document.getElementById('audioTab');

    tabs.forEach(tab => {
        tab.onclick = () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            const tabName = tab.dataset.tab;
            if (tabName === 'video') {
                videoTab.style.display = 'grid';
                audioTab.style.display = 'none';
            } else {
                videoTab.style.display = 'none';
                audioTab.style.display = 'grid';
            }
        };
    });

    function formatBytes(bytes) {
        if (!bytes) return 'Unknown';
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(1024));
        return (bytes / Math.pow(1024, i)).toFixed(1) + ' ' + sizes[i];
    }

    function formatDuration(sec) {
        if (!sec) return 'Unknown';
        const mins = Math.floor(sec / 60);
        const secs = sec % 60;
        return mins > 0 ? mins + 'm ' + secs + 's' : secs + 's';
    }

    function formatNumber(num) {
        if (!num) return 'N/A';
        if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
        if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
        return num;
    }

    function triggerDownload(url, filename) {
        fetch('/api/download', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: url, filename: filename })
        }).then(res => {
            if (res.redirected) {
                window.location.href = res.url;
                showToast('Download started: ' + filename);
            } else {
                const a = document.createElement('a');
                a.href = url;
                a.download = filename;
                a.click();
                showToast('Download started: ' + filename);
            }
        }).catch(() => {
            window.open(url, '_blank');
            showToast('Opening download link');
        });
    }

    function renderFormats(formats, isAudio) {
        if (!formats || formats.length === 0) {
            return '<div class="empty-state"><i class="fas fa-folder-open"></i> No formats found</div>';
        }
        
        let html = '';
        for (let f of formats) {
            const size = formatBytes(f.filesize);
            const quality = f.quality || 'Standard';
            const ext = f.ext || (isAudio ? 'mp3' : 'mp4');
            const filename = 'Nexeo_' + quality.replace(/[^a-zA-Z0-9]/g, '_') + '.' + ext;
            
            html += `
                <div class="format-card">
                    <div class="format-info">
                        <div class="format-quality">
                            <i class="${isAudio ? 'fas fa-headphones' : 'fas fa-video'}"></i>
                            ${quality}
                        </div>
                        <div class="format-details">
                            ${size} • .${ext}
                        </div>
                    </div>
                    <button class="download-btn" data-url="${f.url}" data-filename="${filename}">
                        <i class="fas fa-download"></i> Get
                    </button>
                </div>
            `;
        }
        return html;
    }

    function attachEvents() {
        document.querySelectorAll('.download-btn').forEach(btn => {
            btn.onclick = (e) => {
                const url = btn.dataset.url;
                const filename = btn.dataset.filename;
                if (url) triggerDownload(url, filename);
                else showToast('Download URL not available', true);
            };
        });
    }

    const extractBtn = document.getElementById('extractBtn');
    const urlInput = document.getElementById('urlInput');
    const loadingDiv = document.getElementById('loadingIndicator');
    const resultsDiv = document.getElementById('results');
    const infoCard = document.getElementById('infoCard');

    extractBtn.onclick = async () => {
        const url = urlInput.value.trim();
        if (!url) {
            showToast('Please enter a YouTube URL', true);
            return;
        }
        
        if (!url.includes('youtube.com') && !url.includes('youtu.be')) {
            showToast('Please enter a valid YouTube URL', true);
            return;
        }

        loadingDiv.style.display = 'block';
        resultsDiv.style.display = 'none';
        showToast('Extracting video info...');

        try {
            const response = await fetch('/api/extract?url=' + encodeURIComponent(url));
            const data = await response.json();

            if (data.error) {
                showToast('Error: ' + data.error, true);
                loadingDiv.style.display = 'none';
                return;
            }

            const thumbUrl = data.thumbnails && data.thumbnails[0] ? data.thumbnails[0].url : '';
            infoCard.innerHTML = `
                <div class="thumbnail">
                    <img src="${thumbUrl}" onerror="this.src='https://via.placeholder.com/200?text=Nexeo'">
                </div>
                <div class="video-details">
                    <div class="video-title">${data.title || 'Unknown Title'}</div>
                    <div class="video-meta">
                        <span><i class="fab fa-youtube"></i> ${data.channel || 'Unknown'}</span>
                        <span><i class="fas fa-eye"></i> ${formatNumber(data.views)} views</span>
                        <span><i class="fas fa-thumbs-up"></i> ${formatNumber(data.likes)} likes</span>
                        <span><i class="fas fa-clock"></i> ${formatDuration(data.duration)}</span>
                    </div>
                </div>
            `;

            videoTab.innerHTML = renderFormats(data.video_formats, false);
            audioTab.innerHTML = renderFormats(data.audio_formats, true);
            attachEvents();
            
            resultsDiv.style.display = 'block';
            loadingDiv.style.display = 'none';
            showToast('Ready to download!');
            
        } catch (err) {
            showToast('Network error: ' + err.message, true);
            loadingDiv.style.display = 'none';
        }
    };

    // Auto extract on paste
    urlInput.addEventListener('paste', () => {
        setTimeout(() => {
            const val = urlInput.value;
            if (val.includes('youtube.com') || val.includes('youtu.be')) {
                extractBtn.click();
            }
        }, 100);
    });

    // Enter key
    urlInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') extractBtn.click();
    });
</script>
</body>
</html>
'''

@app.route('/')
def index():
    """Serve the main page"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/extract')
def extract():
    """Extract video information from YouTube URL"""
    url = request.args.get('url', '')
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'format_sort': ['res', 'tbr'],
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Extract thumbnails
            thumbnails = []
            if 'thumbnails' in info:
                for thumb in info['thumbnails']:
                    if thumb.get('url'):
                        thumbnails.append({
                            'url': thumb['url'],
                            'width': thumb.get('width', 0),
                            'height': thumb.get('height', 0)
                        })
                thumbnails.sort(key=lambda x: x.get('width', 0) or 0, reverse=True)
            
            # Extract video formats (with audio)
            video_formats = []
            audio_formats = []
            seen_quality = set()
            
            for f in info.get('formats', []):
                # Video + Audio combined
                if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                    height = f.get('height')
                    if height:
                        if height >= 2160:
                            quality = '4K'
                        elif height >= 1440:
                            quality = '2K'
                        elif height >= 1080:
                            quality = '1080p'
                        elif height >= 720:
                            quality = '720p'
                        elif height >= 480:
                            quality = '480p'
                        elif height >= 360:
                            quality = '360p'
                        else:
                            quality = f'{height}p'
                        
                        format_data = {
                            'itag': f.get('format_id'),
                            'ext': f.get('ext', 'mp4'),
                            'filesize': f.get('filesize'),
                            'bitrate': f.get('tbr'),
                            'url': f.get('url'),
                            'quality': quality,
                            'resolution': f.get('resolution', ''),
                            'fps': f.get('fps')
                        }
                        if quality not in seen_quality:
                            seen_quality.add(quality)
                            video_formats.append(format_data)
                
                # Audio only
                elif f.get('acodec') != 'none' and f.get('vcodec') == 'none':
                    audio_quality = f.get('abr')
                    if audio_quality:
                        quality_text = f'{int(audio_quality)} kbps'
                    else:
                        quality_text = 'Audio'
                    
                    audio_formats.append({
                        'itag': f.get('format_id'),
                        'ext': f.get('ext', 'mp3'),
                        'filesize': f.get('filesize'),
                        'bitrate': f.get('abr'),
                        'url': f.get('url'),
                        'quality': quality_text
                    })
            
            # Sort formats
            quality_order = ['4K', '2K', '1080p', '720p', '480p', '360p', '240p']
            video_formats.sort(key=lambda x: quality_order.index(x['quality']) if x['quality'] in quality_order else 999)
            audio_formats.sort(key=lambda x: x.get('bitrate', 0) or 0, reverse=True)
            
            # Clean title
            title = info.get('title', 'Unknown')
            title = re.sub(r'[^\x00-\x7F]+', '', title)
            
            result = {
                'success': True,
                'title': title[:100],
                'duration': info.get('duration'),
                'channel': info.get('uploader', 'Unknown'),
                'views': info.get('view_count'),
                'likes': info.get('like_count'),
                'thumbnails': thumbnails[:3],
                'video_formats': video_formats[:15],
                'audio_formats': audio_formats[:10]
            }
            return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download', methods=['POST'])
def download():
    """Redirect to download URL"""
    data = request.get_json()
    url = data.get('url', '')
    filename = data.get('filename', 'download.mp4')
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    # Redirect to the actual video URL
    from flask import redirect
    return redirect(url)

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Nexeo YT Downloader is running!'})

if __name__ == '__main__':
    print('''
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     🎬 NEXEO YT DOWNLOADER - FLASK EDITION 🎬              ║
║                                                              ║
║     📱 Open in browser: http://localhost:5000              ║
║     🎵 Audio Fixed: YES - Videos now include sound!        ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    ''')
    app.run(host='0.0.0.0', port=5000, debug=True)