#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成「实验9 实验报告」。

用法：python build_report9.py <模板.docx> <输出.docx>
模板取上一份报告（实验8）的封面，本脚本删去其正文后按实验9内容重排七节。
"""
import os
import re
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EXP9 = os.path.join(REPO, 'experiment-report', '实验9')
CODE_PT = 10.5

HEADINGS = ('实验目的', '实验内容和要求', '主要仪器设备', '实验原理', '源程序',
            '实验步骤与调试', '实验结果与分析')

CJK = '\\u3000-\\u303f\\u4e00-\\u9fff\\uff00-\\uffef'


def tight(text):
    text = re.sub('(?<=[' + CJK + '])[ ]+(?=[A-Za-z0-9%])', '', text)
    text = re.sub('(?<=[A-Za-z0-9%])[ ]+(?=[' + CJK + '])', '', text)
    return text


def read_c(name):
    raw = open(os.path.join(EXP9, name), 'rb').read()
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        text = raw.decode('gbk')
    return text.replace('\r\n', '\n').rstrip('\n')


def set_font(run, western='Times New Roman', east='宋体', size=12, bold=False):
    run.font.size = Pt(size)
    run.bold = bold
    run.font.name = western
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.find(qn('w:rFonts'))
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.insert(0, fonts)
    fonts.set(qn('w:ascii'), western)
    fonts.set(qn('w:hAnsi'), western)
    fonts.set(qn('w:eastAsia'), east)
    fonts.set(qn('w:cs'), western)


def add_paragraph(doc, kind, text=''):
    if kind != 'code':
        text = tight(text)
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    if kind == 'heading':
        pf.first_line_indent = Pt(0)
        pf.line_spacing = 1.5
        run = p.add_run(text)
        set_font(run, size=14, bold=True)
    elif kind in ('body', 'label', 'boldlabel'):
        pf.first_line_indent = Pt(21)
        pf.line_spacing = 1.5
        run = p.add_run(text)
        set_font(run, bold=(kind == 'boldlabel'))
    elif kind == 'sub':
        pf.first_line_indent = Pt(12.1)
        pf.line_spacing = 1.5
        run = p.add_run(text)
        set_font(run, bold=True)
    elif kind == 'code':
        pf.first_line_indent = Pt(0)
        pf.left_indent = Pt(42.8)
        pf.line_spacing = 1.0
        run = p.add_run(text)
        set_font(run, western='Consolas', size=CODE_PT)
    return p


def add_code_block(doc, name):
    for line in read_c(name).split('\n'):
        add_paragraph(doc, 'code', line)


PURPOSE = [
    '1. 掌握按位运算的概念和方法，学会使用位运算符。',
    '2. 学会通过位运算实现对某些位的操作。',
    '3. 学会使用文件打开、关闭、读、写等文件操作函数。',
    '4. 学会用缓冲文件系统对文件进行简单的操作。',
]

CONTENT = [
    ('sub', '1．实验内容1'),
    ('body', '试编写一个程序完成：取一个整数b从右端的4-6位。'),
    ('body', '实验要求：（1）要求位运算实现。（2）输入事先已编好的程序，并运行该程序。分析运行结果是否正确。'),
    ('sub', '2．实验内容2'),
    ('body', '试编写一个程序完成：从键盘输入一个字符串，将其中的小写字母全部转换成大写字母，然后输出到一个磁盘文件“test”中保存。输入的字符串以“！”结束。'),
    ('body', '实验要求：输入事先已编好的程序，并运行该程序。分析运行结果是否正确。'),
    ('sub', '3．实验内容3'),
    ('body', '试编写一个程序完成：有两个磁盘文件“A”和“B”，各存放一行字母，今要求把这两个文件中的信息合并（按字母顺序排列），输出到一个新文件“C”中去。'),
    ('body', '实验要求：输入事先已编好的程序，并运行该程序。分析运行结果是否正确。'),
]

PRINCIPLE = [
    ('label', '实验9-1：从右端数第4～6位，先把整数b右移3位，把这三位移到最低三位，再与7（二进制111）按位与。右移用>>，按位与用&，与7相与后其余高位全部清零。'),
    ('label', "实验9-2：用getchar()逐字符读入，循环条件同时判断ch!=EOF和ch!='!'，因此空格也能读入，遇到感叹号停止。小写字母在'a'到'z'之间时加上('A'-'a')即可转成大写。"),
    ('label', "实验9-2：循环结束后手动补写'!'和字符串结束符'\\0'，再用fopen(\"test\",\"w+\")打开文件，fprintf(fp,\"%s\",a)把整个字符串写入磁盘文件，最后fclose(fp)关闭文件。"),
    ('label', '实验9-3：用fopen(\"A\",\"r\")和fopen(\"B\",\"r\")分别读取两个文件，fscanf(fpa,\"%s\",a)与fscanf(fpb,\"%s\",b)得到两行字符串，strcat(a,b)完成拼接。'),
    ('label', '实验9-3：拼接后用双重循环做冒泡排序，若a[i]>a[j]就交换两个字符。小写字母的ASCII码从97到122连续递增，所以按ASCII升序排列就是按a-z字母顺序排列；最后写入文件C。'),
]

SOURCE = [
    ('实验9-1：', '9-1.c'),
    ('实验9-2：', '9-2.c'),
    ('实验9-3：', '9-3.c'),
]

STEPS = [
    ('body', '（1）实验步骤：'),
    ('body', '1. 打开Dev-C++，按三道题目分别建立9-1.c、9-2.c、9-3.c。'),
    ('body', '2. 9-1输入整数b，先执行b=b>>3，再执行result=b&7，输出右端第4～6位组成的数。'),
    ('body', '3. 9-2用getchar()读到感叹号为止，把小写字母转大写，补写感叹号和结束符，再写入文件test。'),
    ('body', '4. 9-3从文件A、B读取字符串，拼接后用冒泡排序按ASCII升序排列，结果写入文件C。'),
    ('body', '5. 分别编译运行，检查输出结果以及test、C文件的内容是否与手工分析一致。'),
    ('body', '（2）调试过程与错误记录：'),
    ('body', '实验9-1与实验9-3在编写、编译和运行过程中未出现报错；实验9-2共遇到五处问题，分别记录如下。'),
    ('body', '错误一：9-2输入函数选择错误。'),
    ('body', '错误现象：最初使用scanf(\"%s\",a)，无法在输入感叹号时停止，遇到空格也会中断读取。'),
    ('body', '原因分析：%s以空白字符作为输入结束标志，不识别感叹号，也不能读取空格。'),
    ('body', "解决办法：改用getchar()逐字符读取，循环条件判断ch!='!'和ch!=EOF。"),
    ('body', '调试结果：输入Hello!时能正确读到感叹号前的所有字符。'),
    ('body', '错误二：9-2结束符感叹号处理错误。'),
    ('body', '错误现象：最终生成的test文件缺少题目要求的感叹号。'),
    ('body', '原因分析：getchar()读到感叹号后直接退出循环，没有把该字符存入数组。'),
    ('body', "解决办法：循环结束后手动补写a[i]='!'，再补a[i+1]='\\0'。"),
    ('body', '调试结果：test文件中保留感叹号。'),
    ('body', '错误三：9-2文件名写错。'),
    ('body', '错误现象：代码中写成fopen(\"file\",\"w+\")，输出文件名与题目要求不一致。'),
    ('body', '原因分析：没有严格按题目要求把文件命名为test。'),
    ('body', '解决办法：改成fopen(\"test\",\"w+\")。'),
    ('body', '调试结果：生成的磁盘文件名为test。'),
    ('body', '错误四：9-2的fprintf函数使用错误。'),
    ('body', '错误现象：写成fprintf(fp,a)，编译出现警告，运行结果不可靠。'),
    ('body', '原因分析：fprintf的第二个参数必须是格式控制字符串，不能直接传字符数组。'),
    ('body', '解决办法：改成fprintf(fp,\"%s\",a)。'),
    ('body', '调试结果：字符串按预期写入文件，警告消失。'),
    ('body', '错误五：9-2字符串结束符漏写反斜杠。'),
    ('body', '错误现象：test文件内容变成HELLO!0，末尾多出一个字符0。'),
    ('body', "原因分析：代码写成a[i+1]='0'，这是字符'0'（ASCII码48），不是字符串结束符'\\0'（ASCII码0）。"),
    ('body', "解决办法：改成a[i+1]='\\0'。"),
    ('body', '调试结果：test文件内容为HELLO!，末尾没有多余字符。'),
    ('body', '（3）最终运行验证：'),
    ('body', '实验9-1输入123，输出7；9-2输入Hello!，生成test文件内容HELLO!；9-3读取A=hello、B=world，生成C文件内容dehllloorw。'),
    ('body', '结果说明：三段程序均编译通过；9-1和9-3未出现报错，9-2的五处问题已逐项解决，运行结果与手工分析一致。'),
]

ANALYSIS = [
    ('body', '（1）实验9-1运行结果与分析：'),
    ('body', '输入b=123，其二进制为01111011。从右端数第4～6位是111，程序输出7。'),
    ('body', '分析：b>>3得到15（00001111），原来第4～6位被移到最低三位；再与7（00000111）按位与，保留低三位111并清零其余位，结果为7。说明右移和按位与的组合可以提取指定连续二进制位。'),
    ('body', '（2）实验9-2运行结果与分析：'),
    ('body', '输入Hello!，生成的test文件内容为HELLO!。'),
    ('body', "分析：H原本是大写保持不变，ello四个小写字母分别减去32变成ELLO，感叹号由补写语句保存，'\\0'保证fprintf按字符串正确结束。五处错误修正后，文件名、格式串和结束符都符合题目要求。"),
    ('body', '（3）实验9-3运行结果与分析：'),
    ('body', '文件A内容为hello，文件B内容为world。程序先拼接成helloworld，再按ASCII升序排列，写入文件C的内容为dehllloorw。'),
    ('body', '分析：冒泡排序在a[i]>a[j]时交换两个字符，经过双重循环后字符从小到大排列。由于本题数据全是小写英文字母，ASCII升序与a-z字母顺序一致。当前C文件内容与程序逻辑一致。'),
    ('body', '（4）实验总结：'),
    ('body', '通过本次实验，掌握了右移和按位与提取指定二进制位的方法，学会用getchar()逐字符读入并以指定字符结束，能用fopen、fprintf、fclose完成简单文件读写，也练习了用冒泡排序把拼接后的字符按ASCII升序排列。'),
    ('body', '待改进：9-3中fscanf(\"%s\",a)和strcat(a,b)没有限制长度，若A、B文件内容过长可能越界；可以改成限宽读取并检查拼接后的总长度。9-1和9-3本轮没有报错，9-2的五处问题已按要求记录并解决。'),
]


def cover(doc):
    """改封面：实验项目名称、编号、实验时间。"""
    p2 = doc.paragraphs[2]
    for run in p2.runs:
        if '实验8 结构体和共用体' in run.text:
            run.text = run.text.replace('实验8 结构体和共用体', '实验9 位运算和文件')
        elif run.text == '8':
            run.text = '9'
    p3 = doc.paragraphs[3]
    for run in p3.runs:
        if run.text == '8060651108':
            run.text = '8060651109'
    p6 = doc.paragraphs[6]
    for run in p6.runs:
        if run.text == '8':
            run.text = '15'


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    doc = docx.Document(src)
    for p in list(doc.paragraphs)[7:]:
        p._element.getparent().remove(p._element)
    cover(doc)

    def section(title, items):
        add_paragraph(doc, 'heading', title)
        for kind, text in items:
            add_paragraph(doc, kind, text)

    section('实验目的', [('body', t) for t in PURPOSE])
    section('实验内容和要求', CONTENT)
    section('主要仪器设备', [('boldlabel', '仪器：计算机'), ('boldlabel', '实验环境：Windows  Dev C++')])
    section('实验原理', PRINCIPLE)
    add_paragraph(doc, 'heading', '源程序')
    for label, name in SOURCE:
        add_paragraph(doc, 'label', label)
        add_code_block(doc, name)
    section('实验步骤与调试', STEPS)
    section('实验结果与分析', ANALYSIS)

    doc.save(dst)
    print('已生成:', dst)


if __name__ == '__main__':
    main()
