# 教材转写

在school-learning目录运行。需要Python和Poppler的pdfinfo、pdftoppm。第一次用时，把PDF路径和[转写提示词](提示词.md)交给助手。

```powershell
$book = 'advanced-mathematics/docs/高等数学教材上册【第七版】.pdf'
python -X utf8 tools/transcribe/book.py $book
```

每写完4页，重复同一条命令。程序会检查上一组，再显示下一组图片和写入位置。要从第8页做到第276页，每次都加`--start 8 --end 276`。按PDF页序计数，包含首尾两页。

全部完成后，在原命令末尾加`--out '高数转写稿.md'`。程序会检查所有页码、公式和代码块，合并到新文件。已有文件不会被覆盖。单独检查某组时，把PDF路径换成那组的Markdown路径。

PDF旁的`.transcribe/书名.pdf/页码范围/`存放进度。`parts`是转写稿，`pages`是可重新生成的图片。两者都不提交到Git。更换扫描版本时用新文件名。
