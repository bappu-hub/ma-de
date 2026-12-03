import os
import time
from bs4 import BeautifulSoup
from ebooklib import epub
import requests


def generate_epub():
  book = epub.EpubBook()

  # Thiết lập thông tin sách (Bạn có thể đổi tên tùy ý)
  book.set_identifier('da-de-truyen')
  book.set_title('Dạ Đế')
  book.set_language('vi')
  book.add_author('Chiết Chiết Nhĩ Căn')

  # Link mục lục truyện Dạ Đế
  main_url = 'https://giatocvuongtai.com/stories/d-a-de/'

  print(f'Đang tải mục lục từ: {main_url}')
  headers = {
      'User-Agent': (
          'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,'
          ' like Gecko) Chrome/120.0.0.0 Safari/537.36'
      )
  }

  response = requests.get(main_url, headers=headers)
  if response.status_code != 200:
    print('Không thể truy cập trang mục lục!')
    return

  soup = BeautifulSoup(response.text, 'html.parser')

  # Lọc ra tất cả các đường dẫn chương truyện từ mục lục
  links = []
  for a in soup.find_all('a', href=True):
    href = a['href']
    if '/chuong-' in href or 'chapter-' in href:
      if href not in links:
        links.append(href)

  # Đảo ngược lại nếu danh sách bị ngược thứ tự từ mới đến cũ
  links.reverse()
  print(f'Tìm thấy tổng cộng {len(links)} chương.')

  chapters = []
  # Duyệt qua từng chương (Ví dụ ở đây lấy toàn bộ danh sách links tìm được)
  for index, link in enumerate(links):
    print(f'Đang cào chương {index+1}: {link}')
    try:
      chap_res = requests.get(link, headers=headers)
      chap_soup = BeautifulSoup(chap_res.text, 'html.parser')

      # Lấy tiêu đề chương
      title_tag = chap_soup.find('h1')
      title = (
          title_tag.get_text().strip()
          if title_tag
          else f'Chương {index+1}'
      )

      # Lấy nội dung chương (thường nằm trong thẻ có class chứa nội dung)
      content_div = (
          chap_soup.find('div', class_='entry-content')
          or chap_soup.find('div', class_='read-content')
          or chap_soup.find('div', class_='chapter-c')
      )
      content_html = (
          str(content_div) if content_div else '<p>Không có nội dung</p>'
      )

      c = epub.EpubHtml(
          title=title, file_name=f'chap_{index+1}.xhtml', lang='vi'
      )
      c.content = f'<h1>{title}</h1>' + content_html
      book.add_item(c)
      chapters.append(c)
      time.sleep(0.3)  # Nghỉ nhẹ tránh bị chặn
    except Exception as e:
      print(f'Lỗi ở chương {link}: {e}')

  if not chapters:
    print('Không cào được chương nào!')
    return

  book.toc = chapters
  book.add_item(epub.EpubNcx())
  book.add_item(epub.EpubNav())
  book.spine = ['nav'] + chapters

  os.makedirs('output', exist_ok=True)
  output_file = 'output/Da_De.epub'
  epub.write_epub(output_file, book, {})
  print(f'Đã tạo xong file EPUB tại: {output_file}')


if __name__ == '__main__':
  generate_epub()
