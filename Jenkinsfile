pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'bug-automation'
        DOCKER_CREDENTIALS_ID = 'docker-hub-credentials'
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out source code from Git repository...'
                checkout scm
            }
        }

        stage('Install Python Dependencies') {
            steps {
                echo 'Installing python dependencies from requirements.txt...'
                bat 'pip install -r requirements.txt'
            }
        }

        stage('Verify Project') {
            steps {
                echo 'Running verify_setup.py checks...'
                bat 'python verify_setup.py'
            }
        }

        stage('Build Docker Image') {
            steps {
                echo "Building Docker image: ${DOCKER_IMAGE}..."
                bat "docker build -t ${DOCKER_IMAGE}:latest -t ${DOCKER_IMAGE}:${env.BUILD_NUMBER} ."
            }
        }

        stage('Push Image to Docker Hub') {
            steps {
                echo 'Logging into Docker Hub and pushing image tags...'
                withCredentials([usernamePassword(
                    credentialsId: env.DOCKER_CREDENTIALS_ID,
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {

                    bat 'echo %DOCKER_PASS% | docker login -u %DOCKER_USER% --password-stdin'
                    bat "docker push ${DOCKER_IMAGE}:latest"
                    bat "docker push ${DOCKER_IMAGE}:${env.BUILD_NUMBER}"
                }
            }
        }
    }

    post {
        success {
            echo "--------------------------------------------------"
            echo "CI/CD Build #${env.BUILD_NUMBER} COMPLETED SUCCESSFULLY!"
            echo "--------------------------------------------------"
        }

        failure {
            echo "--------------------------------------------------"
            echo "CI/CD Build #${env.BUILD_NUMBER} FAILED!"
            echo "--------------------------------------------------"
        }

        always {
            echo 'Performing workspace clean up...'
            cleanWs()
        }
    }
}