pipeline {
    agent any

    environment {
        // 请根据实际环境修改 mall 后端 API 地址
        API_BASE_URL = "http://192.168.148.128:8080"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup Python') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Run API Tests') {
            steps {
                sh '''
                    . venv/bin/activate
                    export API_BASE_URL=${API_BASE_URL}

                    # 执行所有接口测试用例
                    pytest testcases/ --alluredir=allure-results --clean-alluredir
                '''
            }
        }
    }

    post {
        always {
            // 1. 生成 Allure 报告
            allure includeProperties: false, jdk: '', results: [[path: 'allure-results']]

            // 2. 发送邮件通知 (已移植 UI 测试的邮件逻辑)
            script {
                // 获取当前构建状态，如果为空则默认为 SUCCESS
                def buildStatus = currentBuild.result ?: 'SUCCESS'

                // 动态设置邮件标题，方便手机通知栏直接查看
                def subject = "[${buildStatus}] 接口自动化测试报告 - ${env.JOB_NAME} #${env.BUILD_NUMBER}"

                // 定义邮件正文 (针对 API 测试微调了文案)
                def body = """
                    <h2>🚀 接口自动化测试执行结果</h2>
                    <p><strong>构建状态:</strong> <span style="color:${buildStatus == 'SUCCESS' ? 'green' : 'red'}; font-size: 1.2em;">${buildStatus}</span></p>
                    <p><strong>项目名称:</strong> ${env.JOB_NAME}</p>
                    <p><strong>构建编号:</strong> #${env.BUILD_NUMBER}</p>
                    <hr/>
                    <p><a href="${env.BUILD_URL}allure">👉 点击查看详细 Allure 报告</a></p>
                    <p><a href="${env.BUILD_URL}console">📄 查看控制台日志</a></p>
                """

                // 发送邮件
                emailext (
                    to: '1635341450@qq.com', // 【注意】这里填你的 QQ 邮箱
                    subject: subject,
                    body: body,
                    mimeType: 'text/html',      // 必须开启 HTML 格式
                    attachLog: true             // 可选：将日志作为附件发送，方便排查错误
                )
            }

            // 3. 清理工作空间
            // 排除 allure-results 目录，保留历史数据用于生成趋势图
            cleanWs(
                cleanWhenNotBuilt: false,
                patterns: [[pattern: 'allure-results/**', type: 'EXCLUDE']]
            )
        }
    }
}