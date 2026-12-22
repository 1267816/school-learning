# 计导上机·SQL速通

> 2026-12-20晚。用户说：计导第16周上机考试，内容好像关于数据库，可能是SQL基础。使用的软件、题型待确认。

## 范围

教材《计算机导论（第4版）》第6章「数据库系统及其应用」的目录里，SQL部分到这三节：

- 6.2 结构化查询语言（SQL）概述
- 6.3 SQL的数据定义操作
- 6.4 SQL的数据查询操作
- 6.5 SQL的数据更新操作

上机大概率就考6.3–6.5：会写create table / insert / select / update / delete。

## SQLite 基本用法

### 在线版 sqliteonline.com（现在先用这个）

1. 浏览器打开 <https://sqliteonline.com>；默认就是 SQLite。
2. 点中间的大编辑框，`Ctrl+A`全选，`Backspace`删掉它自带的示例。
3. 把要跑的 SQL 粘进去，点左上角▶`Run`（快捷键`Shift+Enter`）。
4. 跑完看下面：查询的`Result`表格会出来；左边`Tables`里会多出你新建的表。
5. 可以一次跑多条语句，每条以`;`结尾。重复跑`create table`会报`table student already exists`，不是语法错。
6. 网页刷新/关掉后，临时的表可能就没了，练习够用。

### SQLite 是什么、和课上SQL的小差别

- SQLite不用装服务器；一个`test.db`文件就是一间数据库。
- 分页前几名用`limit`：`select * from student limit 3;`（不是SQL Server的`top`）。
- 看表里有哪些列：`pragma table_info(student);`（像`select`一样跑）。
- 建表时`integer primary key`就是自增主键；`varchar(20)`也能建表，但SQLite不强制长度。
- 常见类型：`integer`、`real`、`text`、`blob`、`null`；`char`、`varchar`、`decimal`也能用。
- 字符串还是用英文单引号；`null`判断用`is null`／`is not null`。

### 本机命令行（可选）

这台电脑现在没装`sqlite3`命令行，暂时用上面网页版就行。若以后装了：`sqlite3 test.db`进交互界面；点命令有`.tables`（看表）、`.schema student`（看建表语句）、`.headers on`、`.mode column`、`.read setup.sql`、`.quit`。点命令单独一行，不加分号；SQL语句仍以`;`结尾。

### 一句话

先跑`create table`→`insert`→`select`；改和删用`update`／`delete`，`where`一定要带。

## 最小语法（先背这一套）

### 1. 建表

```sql
create table student (
    sno   char(10)     primary key,
    sname varchar(20)  not null,
    age   int,
    score decimal(5,2)
);
```

### 2. 插数据

```sql
insert into student (sno, sname, age, score)
values ('2026001', '张三', 18, 88.5);
```

### 3. 查数据

```sql
select sname, score
from student
where age >= 18
order by score desc;
```

### 4. 改 / 删

```sql
update student set score = 90 where sno = '2026001';
delete from student where sno = '2026001';
```

## 常考子句

| 想干什么 | 写法 |
| --- | --- |
| 条件 | `where age >= 18 and score > 60` |
| 包含 | `where age in (18,19)` |
| 区间 | `where score between 60 and 80` |
| 模糊 | `where sname like '张%'`（`%`任意多个字符，`_`一个） |
| 空值 | `where score is null`；不是`= null` |
| 去重 | `select distinct major from student;` |
| 计数/求和 | `select count(*) from student;`、`sum(score)`、`avg(score)`、`max(score)`、`min(score)` |
| 分组 | `select major, count(*) from student group by major having count(*) >= 2;` |
| 排序 | `order by score desc`（降序）/ `asc`（升序） |
| 两表连起来 | `from student join sc on student.sno = sc.sno` |
| 子查询 | `where score > (select avg(score) from sc)` |

前N名：SQL Server用`select top 3 ...`，MySQL用`... limit 3`；看考试用哪个软件。

## 上机易错点

- 列名、表名要按题目给的写，别自创。
- 字符串用英文单引号：`'张三'`；不要用中文引号。
- 判断相等是`=`，不是`==`。
- 分号结尾；SQL不区分大小写；按老师要求，关键字一律小写。
- 先读题给的数据库/表，先`select * from 表`看看数据，再动手。
- `update`、`delete`一定要带`where`，否则改/删全表。
- `where`写在`from`后面，不能写到`select`前面。
- 别用`null`做`=`或`<>`比较，用`is null`/`is not null`。
- 做完回读一遍数据确认结果。

## 今晚怎么学

1. 先看一遍上面模板，手敲一遍（别只截图）。
2. 对照课本第6章6.3–6.5的例题。
3. 打开牛客SQL题库（<https://www.nowcoder.com/ta/sql>）或菜鸟SQL教程（<https://www.runoob.com/sql/sql-tutorial.html>），先挑最简单的`select`题做5道。