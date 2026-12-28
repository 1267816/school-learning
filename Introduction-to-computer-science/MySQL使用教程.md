# MySQL使用教程

面向计算机导论课程的本地练习教程，基于本机已安装的MySQL 8.0.28。所有示例均可直接复制执行。

## 1. 本机环境与连接

| 项目 | 内容 |
| --- | --- |
| 安装目录 | `D:\mysql-8.0.28-winx64` |
| 配置文件 | `D:\mysql-8.0.28-winx64\my.ini` |
| 账号与密码 | `root`／`root` |
| 端口 | `3306` |
| 字符集 | `utf8mb4` |

启动与连接：

1. 开机已自动启动；若连不上，双击`D:\mysql-8.0.28-winx64\start_mysql.vbs`，无窗口启动。
2. 新开终端，执行`mysql -u root -p`，输入密码`root`后回车。
3. 提示符变为`mysql>`即连接成功，输入`exit`退出。

若不关闭密码警告，可在命令行直接写`mysql -u root -proot`（`-p`与密码之间不加空格）。命令行中文显示乱码时，先执行`chcp 65001`切换控制台编码，再进入mysql。

常用元命令：

```sql
SHOW DATABASES;        -- 查看所有数据库
USE 库名;              -- 切换当前数据库
SHOW TABLES;           -- 查看当前库的表
DESC 表名;             -- 查看表结构
STATUS;                -- 查看连接信息
\q                     -- 退出，等同于exit
```

## 2. SQL分类

| 类别 | 作用 | 代表语句 |
| --- | --- | --- |
| DDL | 定义库、表结构 | `CREATE`、`DROP`、`ALTER` |
| DML | 增删改数据 | `INSERT`、`UPDATE`、`DELETE` |
| DQL | 查询数据 | `SELECT` |
| DCL | 权限控制 | `GRANT`、`REVOKE` |

每条语句以分号`;`结尾。关键字不区分大小写，惯例是关键字大写、表名与列名小写。

## 3. 数据库操作

```sql
CREATE DATABASE exam;                              -- 创建库
CREATE DATABASE IF NOT EXISTS exam DEFAULT CHARACTER SET utf8mb4;
SHOW DATABASES;
USE exam;
SELECT DATABASE();                                 -- 查看当前库
DROP DATABASE exam;                                -- 删除库，不可恢复
```

## 4. 表操作

### 4.1 创建表

```sql
CREATE TABLE student (
    sno   CHAR(10) PRIMARY KEY,
    sname VARCHAR(20) NOT NULL,
    sex   CHAR(2),
    age   INT,
    dept  VARCHAR(30)
);
```

常用列类型：

| 类型 | 用途 |
| --- | --- |
| `INT` | 整数 |
| `DECIMAL(5,2)` | 精确小数，共5位、小数2位，适合成绩和金额 |
| `CHAR(10)` | 定长字符串，适合学号等固定长度编码 |
| `VARCHAR(20)` | 变长字符串，适合姓名 |
| `DATE` | 日期，格式`YYYY-MM-DD` |
| `DATETIME` | 日期时间 |

常用约束：`PRIMARY KEY`主键、`NOT NULL`非空、`UNIQUE`唯一、`DEFAULT`默认值、`FOREIGN KEY`外键、`AUTO_INCREMENT`自增。

### 4.2 修改与删除表

```sql
ALTER TABLE student ADD COLUMN email VARCHAR(50);
ALTER TABLE student MODIFY COLUMN age TINYINT;
ALTER TABLE student DROP COLUMN email;
DESC student;
DROP TABLE student;
```

## 5. 数据增删改

```sql
INSERT INTO student VALUES ('2026001','张三','男',19,'计算机');
INSERT INTO student (sno,sname,sex,age,dept) VALUES ('2026002','李四','女',20,'软件工程');
INSERT INTO student (sno,sname,age) VALUES ('2026003','王五',18),('2026004','赵六',21);

UPDATE student SET age = 20 WHERE sno = '2026001';
UPDATE student SET dept = '人工智能', age = age + 1 WHERE sname = '王五';

DELETE FROM student WHERE sno = '2026004';
DELETE FROM student;    -- 清空表，保留表结构
```

注意：`UPDATE`和`DELETE`不加`WHERE`会作用于全表。执行前可先用相同条件的`SELECT`确认影响范围。

## 6. 数据查询

```sql
SELECT * FROM student;                                    -- 查询全部列
SELECT sno,sname,age FROM student;                        -- 指定列
SELECT sname AS 姓名, age AS 年龄 FROM student;            -- 别名
SELECT DISTINCT dept FROM student;                        -- 去重
```

条件筛选：

```sql
SELECT * FROM student WHERE age >= 20;
SELECT * FROM student WHERE dept = '计算机' AND age < 21;
SELECT * FROM student WHERE dept IN ('计算机','软件工程');
SELECT * FROM student WHERE sname LIKE '张%';             -- %匹配任意字符，_匹配单个字符
SELECT * FROM student WHERE age BETWEEN 18 AND 20;
SELECT * FROM student WHERE dept IS NULL;
```

排序与分页：

```sql
SELECT * FROM student ORDER BY age DESC, sno ASC;
SELECT * FROM student ORDER BY age DESC LIMIT 3;          -- 前3条
SELECT * FROM student ORDER BY age DESC LIMIT 2,3;        -- 从第3条起取3条
```

聚合与分组：

```sql
SELECT COUNT(*) AS 人数, AVG(age) AS 平均年龄,
       MAX(age) AS 最大年龄, MIN(age) AS 最小年龄, SUM(age) AS 年龄总和
FROM student;

SELECT dept, COUNT(*) AS 人数, AVG(age) AS 平均年龄
FROM student
GROUP BY dept
HAVING COUNT(*) >= 1
ORDER BY 人数 DESC;
```

规则：`WHERE`在分组前过滤行，不能写聚合函数；`HAVING`在分组后过滤组，可以写聚合函数。默认开启`ONLY_FULL_GROUP_BY`，`SELECT`中除聚合函数外的列都必须出现在`GROUP BY`中。

## 7. 多表查询与子查询

先建立课程表和选课表：

```sql
CREATE TABLE course (
    cno   CHAR(10) PRIMARY KEY,
    cname VARCHAR(40) NOT NULL,
    credit DECIMAL(3,1)
);

CREATE TABLE sc (
    sno   CHAR(10),
    cno   CHAR(10),
    grade DECIMAL(5,2),
    PRIMARY KEY (sno,cno),
    FOREIGN KEY (sno) REFERENCES student(sno),
    FOREIGN KEY (cno) REFERENCES course(cno)
);
```

内连接查询学生姓名、课程名和成绩：

```sql
SELECT s.sname, c.cname, sc.grade
FROM student AS s
JOIN sc ON s.sno = sc.sno
JOIN course AS c ON sc.cno = c.cno
ORDER BY sc.grade DESC;
```

左连接保留没有选课的学生：

```sql
SELECT s.sname, sc.grade
FROM student AS s
LEFT JOIN sc ON s.sno = sc.sno;
```

分组统计每人平均分：

```sql
SELECT s.sno, s.sname, AVG(sc.grade) AS 平均分
FROM student AS s
JOIN sc ON s.sno = sc.sno
GROUP BY s.sno, s.sname
HAVING AVG(sc.grade) >= 60;
```

子查询示例，查询成绩高于全班平均分的学生：

```sql
SELECT sname, sno FROM student
WHERE sno IN (
    SELECT sno FROM sc WHERE grade > (SELECT AVG(grade) FROM sc)
);
```

## 8. 事务与索引

事务保证一组操作要么全部成功，要么全部撤销：

```sql
START TRANSACTION;
UPDATE sc SET grade = grade - 5 WHERE sno = '2026001';
UPDATE sc SET grade = grade + 5 WHERE sno = '2026002';
COMMIT;        -- 提交
-- ROLLBACK;   -- 改为回滚时执行
```

索引用于加快查询，适合经常出现在`WHERE`、`JOIN`、`ORDER BY`中的列：

```sql
CREATE INDEX idx_student_dept ON student(dept);
SHOW INDEX FROM student;
DROP INDEX idx_student_dept ON student;
```

## 9. 完整练习脚本

以下脚本可直接整段粘贴运行，生成一套三表测试数据：

```sql
DROP DATABASE IF EXISTS teach;
CREATE DATABASE teach DEFAULT CHARACTER SET utf8mb4;
USE teach;

CREATE TABLE student (
    sno   CHAR(10) PRIMARY KEY,
    sname VARCHAR(20) NOT NULL,
    sex   CHAR(2),
    age   INT,
    dept  VARCHAR(30)
);

CREATE TABLE course (
    cno    CHAR(10) PRIMARY KEY,
    cname  VARCHAR(40) NOT NULL,
    credit DECIMAL(3,1)
);

CREATE TABLE sc (
    sno   CHAR(10),
    cno   CHAR(10),
    grade DECIMAL(5,2),
    PRIMARY KEY (sno,cno),
    FOREIGN KEY (sno) REFERENCES student(sno),
    FOREIGN KEY (cno) REFERENCES course(cno)
);

INSERT INTO student VALUES
('2026001','张三','男',19,'计算机'),
('2026002','李四','女',20,'软件工程'),
('2026003','王五','男',18,'计算机'),
('2026004','赵六','女',21,'人工智能');

INSERT INTO course VALUES
('C01','数据库原理',3.0),
('C02','数据结构',4.0),
('C03','计算机导论',2.0),
('C04','操作系统',3.5);

INSERT INTO sc VALUES
('2026001','C01',88),('2026001','C02',92),('2026001','C03',85),
('2026002','C01',95),('2026002','C03',90),('2026002','C04',87),
('2026003','C02',76),('2026003','C03',82),
('2026004','C01',91),('2026004','C04',89);
```

## 10. 练习题

基于第9节的`teach`库完成：

1. 查询所有计算机专业学生的学号和姓名。
2. 查询年龄在19到20岁之间的女生姓名和专业。
3. 查询姓"李"的学生信息。
4. 按课程号统计每门课的平均分、最高分和选课人数。
5. 查询选修了"数据库原理"且成绩大于90分的学生姓名和成绩。
6. 查询每个学生的学号、姓名及其选课门数和平均分，未选课的学生也列出。
7. 查询平均分最高的前2名学生。
8. 把"C03"课程的学分改为3.0。
9. 删除"赵六"的选课记录，再删除该学生。
10. 查询至少选修了2门课的学生姓名。

参考语句：

```sql
-- 1
SELECT sno,sname FROM student WHERE dept = '计算机';
-- 2
SELECT sname,dept FROM student WHERE age BETWEEN 19 AND 20 AND sex = '女';
-- 3
SELECT * FROM student WHERE sname LIKE '李%';
-- 4
SELECT cno,AVG(grade) AS 平均分,MAX(grade) AS 最高分,COUNT(*) AS 选课人数
FROM sc GROUP BY cno;
-- 5
SELECT s.sname,sc.grade FROM student s
JOIN sc ON s.sno = sc.sno JOIN course c ON sc.cno = c.cno
WHERE c.cname = '数据库原理' AND sc.grade > 90;
-- 6
SELECT s.sno,s.sname,COUNT(sc.cno) AS 选课门数,AVG(sc.grade) AS 平均分
FROM student s LEFT JOIN sc ON s.sno = sc.sno
GROUP BY s.sno,s.sname;
-- 7
SELECT s.sname,AVG(sc.grade) AS 平均分
FROM student s JOIN sc ON s.sno = sc.sno
GROUP BY s.sno,s.sname ORDER BY 平均分 DESC LIMIT 2;
-- 8
UPDATE course SET credit = 3.0 WHERE cno = 'C03';
-- 9
DELETE FROM sc WHERE sno = (SELECT sno FROM student WHERE sname = '赵六');
DELETE FROM student WHERE sname = '赵六';
-- 10
SELECT s.sname FROM student s JOIN sc ON s.sno = sc.sno
GROUP BY s.sno,s.sname HAVING COUNT(*) >= 2;
```

## 11. 常见报错

| 报错 | 原因与处理 |
| --- | --- |
| `ERROR 1045` | 账号或密码错误，本机为`root`／`root` |
| `ERROR 1049` | 数据库不存在，先`CREATE DATABASE`或检查`USE`的库名 |
| `ERROR 1146` | 表不存在，先`USE`正确的库再`SHOW TABLES`确认 |
| `ERROR 1054` | 列名不存在，用`DESC 表名`核对列名 |
| `ERROR 1064` | SQL语法错误，检查引号、逗号、括号和关键字拼写 |
| `ERROR 1052` | 多表查询时列名有歧义，给列加表别名前缀，如`s.sno` |
| `ERROR 1140` | 违反`ONLY_FULL_GROUP_BY`，把`SELECT`中未聚合的列补进`GROUP BY` |
| `ERROR 1452` | 外键约束失败，插入`sc`前先确认`student`和`course`中已有对应编号 |
| 中文乱码 | 命令行先执行`chcp 65001`，建库建表时指定`utf8mb4` |
