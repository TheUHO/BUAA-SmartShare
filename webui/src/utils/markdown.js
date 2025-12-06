// Markdown 渲染
import { marked } from 'marked'
import DOMPurify from 'dompurify'

function escapeHtml(unsafe) {
  if (!unsafe && unsafe !== 0) return ''
  return String(unsafe)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;')
}

// 轻量回退实现（原有逻辑，保留以防 npm 包未安装）
function lightweightRender(text) {
  if (!text && text !== 0) return ''
  let s = escapeHtml(text)

  // 代码块 ```...``` (保留内部原始内容)
  s = s.replace(/```([\s\S]*?)```/g, (m, p1) => {
    return '<pre class="md-code"><code>' + p1.replace(/&lt;/g, '<').replace(/&gt;/g, '>') + '</code></pre>'
  })

  // 行内代码 `...`
  s = s.replace(/`([^`]+)`/g, '<code class="md-inline">$1</code>')

  // 链接 [text](url)
  s = s.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>')

  // 粗体 **text** 或 __text__
  s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
  s = s.replace(/__([^_]+)__/g, '<strong>$1</strong>')

  // 斜体 *text* 或 _text_
  s = s.replace(/\*([^*]+)\*/g, '<em>$1</em>')
  s = s.replace(/_([^_]+)_/g, '<em>$1</em>')

  // 无序列表 - or * at line start
  s = s.replace(/(^|\n)([\s]*[-\*]\s+.+)/g, (m, p1, p2) => '\n' + '<li>' + p2.replace(/^[\s]*[-\*]\s+/, '') + '</li>' )
  s = s.replace(/(\n<li>[\s\S]*?<\/li>\n?)+/g, (m) => {
    const items = m.match(/<li>[\s\S]*?<\/li>/g) || []
    return '<ul>' + items.join('') + '</ul>'
  })

  // 换行转换为 <br/>
  s = s.replace(/\n/g, '<br/>')

  return s
}

export function renderMarkdown(text) {
  try {
    const raw = marked.parse(String(text || ''))
    if (typeof window !== 'undefined' && DOMPurify && DOMPurify.sanitize) {
      return DOMPurify.sanitize(raw)
    }
    return raw
  } catch (e) {
    console.warn('marked/DOMPurify 渲染失败，回退到轻量实现:', e)
    return lightweightRender(text)
  }
}

export default renderMarkdown
