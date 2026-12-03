import os
import time
from bs4 import BeautifulSoup
from ebooklib import epub
import requests


def generate_epub():
  book = epub.EpubBook()

  book.set_identifier('da-de-truyen')
  book.set_title('Dạ Đế')
  book.set_language('vi')
  book.add_author('Gia Tộc Vượng Tài')

  main_url = 'https://giatocvuongtai.com/stories/d-a-de/'
  print(f'Đang tải mục lục từ: {main_url}')

  headers = {
      'User-Agent': (
          'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,'
          ' like Gecko) Chrome/122.0.0.0 Safari/537.36'
      )
  }

  response = requests.get(main_url, headers=headers)
  if response.status_code != 200:
    print(f'Lỗi kết nối tới trang mục lục, mã lỗi: {response.status_code}')
    return

  soup = BeautifulSoup(response.text, 'html.parser')

  # Quét toàn bộ thẻ a trên trang mục lục
  links = []
  for a in soup.find_all('a', href=True):
    href = a['href']
    # Lọc lấy các đường dẫn có chứa từ khóa chương hoặc thuộc trang chủ truyện
    if 'giatocvuongtai.com' in href and (
        'chuong-' in href or 'chap' in href or 'tap-' in href
    ):
      if href not in links:
        links.append(href)

  # Nếu không quét được bằng điều kiện trên, thử lấy tất cả các link nằm trong vùng mục lục
  if not links:
    for a in soup.find_all('a', href=True):
      href = a['href']
      if 'd-a-de' in href and href != main_url and href not in links:
        links.append(href)

  print(f'Tìm thấy tổng cộng {len(links)} chương.')

  if not links:
    print('Không tìm thấy link chương nào! Cấu trúc web có thể đã thay đổi.')
    return

  chapters = []
  for index, link in enumerate(links):
    print(f'Đang cào chương {index+1}: {link}')
    try:
      chap_res = requests.get(link, headers=headers)
      if chap_res.status_code != 200:
        continue
      chap_soup = BeautifulSoup(chap_res.text, 'html.parser')

      title_tag = chap_soup.find('h1')
      title = (
          title_tag.get_text().strip()
          if title_tag
          else f'Chương {index+1}'
      )

      # Thử nhiều class chứa nội dung khác nhau của web truyện
      content_div = (
          chap_soup.find('div', class_='entry-content')
          or chap_soup.find('div', class_='read-content')
          or chap_soup.find('div', class_='chapter-content')
          or chap_soup.find('div', class_='text-left')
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
      time.sleep(0.3)
    except Exception as e:
      print(f'Lỗi ở chương {link}: {e}')

  if not chapters:
    print('Không cào được nội dung chương nào!')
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
