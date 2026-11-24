import { motion } from 'framer-motion';
import { Button } from '../components/ui/Button';

function Landing() {
  const features = [
    {
      title: 'Easy Booking',
      description: 'Book appointments with top doctors in just a few clicks',
    },
    {
      title: 'Video Consultations',
      description: 'Connect with doctors online from the comfort of your home',
    },
    {
      title: 'Secure & Private',
      description: 'Your health data is protected with enterprise-grade security',
    },
    {
      title: '24/7 Availability',
      description: 'Access healthcare services anytime, anywhere',
    },
    {
      title: 'Quality Care',
      description: 'Connect with experienced and certified medical professionals',
    },
    {
      title: 'Expert Doctors',
      description: 'Choose from a network of specialists across various fields',
    },
  ];

  return (
    <div className="min-h-screen bg-black">
      {/* Hero Section */}
      <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
        <div className="relative z-10 max-w-7xl mx-auto px-6 py-20 text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <motion.h1
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.8, delay: 0.2 }}
              className="text-7xl md:text-9xl font-bold mb-6 text-white tracking-tight"
            >
              BookMyDoctor
            </motion.h1>
            
            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.8, delay: 0.4 }}
              className="text-xl md:text-2xl text-gray-400 mb-12 max-w-2xl mx-auto font-light"
            >
              Connect with top healthcare professionals. Book appointments online or offline.
            </motion.p>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.6 }}
              className="flex flex-col sm:flex-row gap-4 justify-center"
            >
              <Button 
                size="lg"
                onClick={() => window.location.href = '/login'}
                className="text-lg"
              >
                Sign In
              </Button>
              <Button 
                variant="secondary" 
                size="lg"
                onClick={() => window.location.href = '/register'}
                className="text-lg"
              >
                Register
              </Button>
            </motion.div>
          </motion.div>

          {/* Stats */}
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.8 }}
            className="mt-32 grid grid-cols-2 md:grid-cols-4 gap-12"
          >
            {[
              { value: '500+', label: 'Doctors' },
              { value: '10K+', label: 'Patients' },
              { value: '50K+', label: 'Appointments' },
              { value: '99%', label: 'Satisfaction' },
            ].map((stat, index) => (
              <div key={index} className="text-center">
                <div className="text-5xl md:text-6xl font-bold text-white mb-2">
                  {stat.value}
                </div>
                <div className="text-gray-500 text-sm md:text-base uppercase tracking-wider">
                  {stat.label}
                </div>
              </div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-32 bg-black border-t border-gray-900">
        <div className="max-w-7xl mx-auto px-6">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="text-center mb-20"
          >
            <h2 className="text-4xl md:text-5xl font-bold mb-6 text-white">
              Why BookMyDoctor?
            </h2>
            <p className="text-gray-500 text-lg max-w-2xl mx-auto">
              Healthcare reimagined for the modern world
            </p>
          </motion.div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.6, delay: index * 0.1 }}
              >
                <div className="p-8 border border-gray-900 hover:border-gray-700 transition-all duration-300">
                  <h3 className="text-xl font-semibold text-white mb-3">
                    {feature.title}
                  </h3>
                  <p className="text-gray-500 leading-relaxed">
                    {feature.description}
                  </p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-32 border-t border-gray-900">
        <div className="max-w-4xl mx-auto px-6 text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <h2 className="text-4xl md:text-5xl font-bold mb-6 text-white">
              Get Started Today
            </h2>
            <p className="text-gray-500 text-lg mb-10">
              Join thousands of patients who trust us with their healthcare
            </p>
            <Button 
              size="lg"
              onClick={() => window.location.href = '/register'}
              className="text-lg"
            >
              Create Account
            </Button>
          </motion.div>
        </div>
      </section>
    </div>
  );
}

export default Landing;
