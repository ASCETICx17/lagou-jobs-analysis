# -*-# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH =# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    ## -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyB# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "Rabbit# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas", "NumPy",

    # 数据库
    "MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQL Server", "Elasticsearch# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas", "NumPy",

    # 数据库
    "MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQL Server", "Elasticsearch",
    "HBase", "ClickHouse", "TiDB", "Hive",# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas", "NumPy",

    # 数据库
    "MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQL Server", "Elasticsearch",
    "HBase", "ClickHouse", "TiDB", "Hive", "Hadoop", "Spark", "Flink",

    # DevOps & Cloud
# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas", "NumPy",

    # 数据库
    "MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQL Server", "Elasticsearch",
    "HBase", "ClickHouse", "TiDB", "Hive", "Hadoop", "Spark", "Flink",

    # DevOps & Cloud
    "Docker", "Kubernetes", "Jenkins", "GitLab", "# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas", "NumPy",

    # 数据库
    "MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQL Server", "Elasticsearch",
    "HBase", "ClickHouse", "TiDB", "Hive", "Hadoop", "Spark", "Flink",

    # DevOps & Cloud
    "Docker", "Kubernetes", "Jenkins", "GitLab", "CI/CD# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas", "NumPy",

    # 数据库
    "MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQL Server", "Elasticsearch",
    "HBase", "ClickHouse", "TiDB", "Hive", "Hadoop", "Spark", "Flink",

    # DevOps & Cloud
    "Docker", "Kubernetes", "Jenkins", "GitLab", "CI/CD", "AWS", "阿里云",
    "腾讯云", "华为云", "Azure", "Linux", "Nginx", "# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas", "NumPy",

    # 数据库
    "MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQL Server", "Elasticsearch",
    "HBase", "ClickHouse", "TiDB", "Hive", "Hadoop", "Spark", "Flink",

    # DevOps & Cloud
    "Docker", "Kubernetes", "Jenkins", "GitLab", "CI/CD", "AWS", "阿里云",
    "腾讯云", "华为云", "Azure", "Linux", "Nginx", "Prometheus", "Grafana",

    # AI & Data
    "机器学习", "深度学习", "自然语言处理", "大模型", "LLM", "Transformer",
    "# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas", "NumPy",

    # 数据库
    "MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQL Server", "Elasticsearch",
    "HBase", "ClickHouse", "TiDB", "Hive", "Hadoop", "Spark", "Flink",

    # DevOps & Cloud
    "Docker", "Kubernetes", "Jenkins", "GitLab", "CI/CD", "AWS", "阿里云",
    "腾讯云", "华为云", "Azure", "Linux", "Nginx", "Prometheus", "Grafana",

    # AI & Data
    "机器学习", "深度学习", "自然语言处理", "大模型", "LLM", "Transformer",
    "AIGC", "数据挖掘", "推荐系统",# -*- coding: utf-8 -*-
"""
关键词频率分析
输入: data/cleaned/all_jobs.csv
输出: output/word_freq.json (词频统计数据)
"""
import os
import json
import re
import pandas as pd
from collections import Counter
import jieba

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 技术关键词词典：确保这些词能被正确识别
TECH_DICT = [
    # 编程语言
    "Python", "Java", "C++", "C#", "Golang", "Rust", "Kotlin", "Swift", "TypeScript",
    "JavaScript", "PHP", "Ruby", "Scala", "Shell",

    # 框架 & 库
    "Spring", "SpringBoot", "Spring Cloud", "Django", "Flask", "FastAPI",
    "React", "Vue", "Angular", "Node.js", "Express", "Next.js", "Nuxt",
    "MyBatis", "Hibernate", "JPA", "Redis", "RabbitMQ", "Kafka",
    "PyTorch", "TensorFlow", "Keras", "Scikit-learn", "Pandas", "NumPy",

    # 数据库
    "MySQL", "PostgreSQL", "MongoDB", "Oracle", "SQL Server", "Elasticsearch",
    "HBase", "ClickHouse", "TiDB", "Hive", "Hadoop", "Spark", "Flink",

    # DevOps & Cloud
    "Docker", "Kubernetes", "Jenkins", "GitLab", "CI/CD", "AWS", "阿里云",
    "腾讯云", "华为云", "Azure", "Linux", "Nginx", "Prometheus", "Grafana",

    # AI & Data
    "机器学习", "深度学习", "自然语言处理", "大模型", "LLM", "Transformer",
    "AIGC", "数据挖掘", "推荐系统", "数据仓库", "ETL", "数据治理",

    # 架构 & 设计
    "微服务", "