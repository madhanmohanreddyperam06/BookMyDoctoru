import { motion } from 'framer-motion';

function PatientDashboard() {
  return (
    <div className="min-h-screen bg-black p-8">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
      >
        <div className="flex items-center justify-between mb-12">
          <div>
            <h1 className="text-3xl font-bold text-white mb-1">BookMyDoctor</h1>
            <p className="text-gray-500">Patient Dashboard</p>
          </div>
          <button className="px-4 py-2 border border-gray-700 text-white rounded hover:bg-gray-900 transition-colors">
            Logout
          </button>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          {[
            { label: 'Upcoming', value: '3' },
            { label: 'Completed', value: '12' },
            { label: 'Prescriptions', value: '8' },
            { label: 'Video Calls', value: '5' },
          ].map((stat, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.4, delay: index * 0.05 }}
            >
              <div className="border border-gray-900 p-6 rounded hover:border-gray-700 transition-colors">
                <div className="text-4xl font-bold text-white mb-2">
                  {stat.value}
                </div>
                <div className="text-sm text-gray-500 uppercase tracking-wider">
                  {stat.label}
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        {/* Upcoming Appointments */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.3 }}
          className="mb-12"
        >
          <div className="border border-gray-900 rounded">
            <div className="p-6 border-b border-gray-900">
              <h2 className="text-xl font-semibold text-white">Upcoming Appointments</h2>
              <p className="text-gray-500 text-sm mt-1">Your scheduled appointments</p>
            </div>
            <div className="p-6">
              <div className="space-y-4">
                {[
                  { doctor: 'Dr. John Smith', speciality: 'Cardiology', date: 'Tomorrow, 10:00 AM', type: 'Online' },
                  { doctor: 'Dr. Jane Doe', speciality: 'Dermatology', date: 'Dec 20, 2:30 PM', type: 'Offline' },
                  { doctor: 'Dr. Bob Johnson', speciality: 'Neurology', date: 'Dec 22, 11:00 AM', type: 'Online' },
                ].map((appointment, index) => (
                  <div key={index} className="flex items-center justify-between p-4 bg-gray-900 rounded hover:bg-gray-800 transition-colors">
                    <div>
                      <div className="text-white font-medium">{appointment.doctor}</div>
                      <div className="text-sm text-gray-500">{appointment.speciality}</div>
                    </div>
                    <div className="text-right">
                      <div className="text-white text-sm">{appointment.date}</div>
                      <div className="text-xs text-gray-500">{appointment.type}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </motion.div>

        {/* Recent Prescriptions */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.4 }}
        >
          <div className="border border-gray-900 rounded">
            <div className="p-6 border-b border-gray-900">
              <h2 className="text-xl font-semibold text-white">Recent Prescriptions</h2>
              <p className="text-gray-500 text-sm mt-1">Your latest medical prescriptions</p>
            </div>
            <div className="p-6">
              <div className="space-y-4">
                {[
                  { doctor: 'Dr. John Smith', date: 'Dec 15, 2024', diagnosis: 'Hypertension' },
                  { doctor: 'Dr. Jane Doe', date: 'Dec 10, 2024', diagnosis: 'Skin Allergy' },
                  { doctor: 'Dr. Bob Johnson', date: 'Dec 5, 2024', diagnosis: 'Migraine' },
                ].map((prescription, index) => (
                  <div key={index} className="flex items-center justify-between p-4 bg-gray-900 rounded hover:bg-gray-800 transition-colors">
                    <div>
                      <div className="text-white font-medium">{prescription.doctor}</div>
                      <div className="text-sm text-gray-500">{prescription.diagnosis}</div>
                    </div>
                    <div className="text-sm text-gray-500">{prescription.date}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </div>
  );
}

export default PatientDashboard;
