// ShopLite CI/CD pipeline
def SERVICES = ['product-service', 'order-service', 'frontend']

pipeline {
  agent any

  triggers { githubPush() }   // GitHub webhook

  options {
    timestamps()
    disableConcurrentBuilds()
    skipDefaultCheckout(true)
    buildDiscarder(logRotator(numToKeepStr: '15'))
  }

  parameters {
    booleanParam(name: 'RUN_CLEANUP', defaultValue: false, description: 'Aakhir mein sab kuch delete karo')
    string(name: 'CLEANUP_DELAY_MINUTES', defaultValue: '15', description: 'Cleanup se pehle kitne minute rukna hai')
  }

  environment {
    DOCKERHUB_USER = 'mariazaheer'          // <-- apna DockerHub username likho
    IMAGE_TAG      = "v${BUILD_NUMBER}"
  }

  stages {
    stage('1. Code Fetch') {
      steps {
        deleteDir()
        script {
          def info = checkout scm
          echo "Repository : ${info.GIT_URL}"
          echo "Branch     : ${info.GIT_BRANCH}"
          echo "Commit     : ${info.GIT_COMMIT}"
          echo "Checkout   : SUCCESS"
        }
        sh 'git log -1 --stat'
      }
    }

    stage('2. Build') {
      agent { docker { image 'python:3.12-slim'; reuseNode true } }
      environment { HOME = "${WORKSPACE}" }
      steps { sh 'bash ci/build.sh' }
    }

    stage('3. Unit Tests') {
      agent { docker { image 'python:3.12-slim'; reuseNode true } }
      environment { HOME = "${WORKSPACE}" }
      steps { sh 'bash ci/unit-test.sh' }
      post { always { junit 'reports/unit/*.xml' } }
    }

    stage('4. Docker Images') {
      steps {
        script {
          docker.withRegistry('https://index.docker.io/v1/', 'dockerhub-creds') {
            for (svc in SERVICES) {
              def image = docker.build(
                "${env.DOCKERHUB_USER}/shoplite-${svc}:${env.IMAGE_TAG}",
                "--build-arg APP_VERSION=${env.IMAGE_TAG} services/${svc}")
              image.push()
              image.push('latest')
            }
          }
        }
        sh 'docker images --filter label=project=shoplite'
      }
    }

    stage('5. Functional Tests') {
      steps {
        sh '''
          mkdir -p reports/functional
          export RUN_UID=$(id -u) RUN_GID=$(id -g)
          docker compose -p shoplite-test -f docker-compose.test.yml build tests
          docker compose -p shoplite-test -f docker-compose.test.yml run --rm tests
        '''
      }
      post {
        always {
          sh 'docker compose -p shoplite-test -f docker-compose.test.yml down -v --remove-orphans || true'
          archiveArtifacts artifacts: 'reports/functional/**', allowEmptyArchive: true
          publishHTML(target: [reportDir: 'reports/functional', reportFiles: 'report.html',
            reportName: 'Selenium Report', keepAll: true, alwaysLinkToLastBuild: true, allowMissing: true])
          junit testResults: 'reports/functional/results.xml', allowEmptyResults: true
        }
        failure {
          echo 'Screenshots: Build Artifacts > reports/functional/screenshots'
        }
      }
    }

    stage('6. Kubernetes Deploy') {
      steps { sh 'bash ci/deploy.sh' }
    }

    stage('6c. Fault Tolerance') {
      steps { sh 'bash scripts/fault-demo.sh' }
    }

    stage('7. Prometheus and Grafana') {
      steps {
        withCredentials([string(credentialsId: 'grafana-password', variable: 'GRAFANA_PASSWORD')]) {
          sh 'bash ci/deploy-monitoring.sh'
        }
      }
    }

    stage('8. Cleanup') {
      when { expression { params.RUN_CLEANUP } }
      steps {
        echo "Cleanup ${params.CLEANUP_DELAY_MINUTES} minute baad shuru hoga. Ab app aur Grafana check karo."
        sleep(time: params.CLEANUP_DELAY_MINUTES.toInteger(), unit: 'MINUTES')
        sh 'bash ci/cleanup.sh'
      }
    }
  }

  post {
    success { echo "Pipeline SUCCESS: ${env.IMAGE_TAG}" }
    failure { echo 'Pipeline FAILED: jo stage laal hai uska log dekho. Us ke baad wale stages nahi chale.' }
  }
}
