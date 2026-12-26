pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    triggers {
        githubPush()
    }

    environment {
        IMAGE = 'ibrahimkayani123/devops-a4-web'
        TAG = "build-${env.BUILD_NUMBER}"
        KUBECONFIG = '/var/lib/jenkins/.kube/config'
    }

    stages {
        stage('Build image') {
            steps {
                sh 'echo "RESPONSE_DELAY is $(cat RESPONSE_DELAY)"'
                sh 'docker build -t $IMAGE:$TAG .'
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh 'echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin'
                    sh 'docker push $IMAGE:$TAG'
                }
            }
        }

        stage('Deploy to K3s') {
            steps {
                sh 'kubectl set image deployment/web-deployment web=$IMAGE:$TAG'
                sh 'kubectl rollout status deployment/web-deployment --timeout=180s'
            }
        }
    }

    post {
        always {
            sh 'docker logout'
        }
    }
}
