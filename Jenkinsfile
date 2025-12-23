pipeline {
    agent any

    stages {

        stage('Clone Repo') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/Ajiwtode/trading-journal-mvp.git'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t trading-journal:latest .'
            }
        }

        stage('Stop Old Container') {
            steps {
                sh '''
                docker rm -f trading-journal-app || true
                '''
            }
        }

        stage('Run Container') {
            steps {
                sh '''
                docker run -d -p 8000:8000 --name trading-journal-app trading-journal:latest
                '''
            }
        }
    }
}
